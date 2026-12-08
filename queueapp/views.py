import csv
import json
import logging
from datetime import timedelta
import math
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models import Count, Case, When, Value, IntegerField, Q
from django.http import JsonResponse, HttpResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST, require_GET

from .forms import TokenForm
from .models import QueueToken, DailyTokenCounter

logger = logging.getLogger("queueapp")
HIGH_PRIORITY_TERMS = ("urgent", "emergency", "accessibility", "disability", "wheelchair", "medical", "injured")
# AVG_SERVICE_MINUTES = 5
# Default estimates used until enough real service data is available.
DEFAULT_SERVICE_MINUTES = {
    "Bonafide Certificate": 5,
    "Leaving Certificate": 6,
    "Admission Enquiry": 4,
    "Fee Related": 8,
    "Other": 5,
}

MIN_COMPLETED_SAMPLES = 3
MAX_SERVICE_DURATION_SECONDS = 7200


def log_event(message, level="info"):
    """Write readable events to the configured logger and development terminal."""
    getattr(logger, level, logger.info)(message)


def get_demo_student(request):
    """Create/reuse a synthetic student tied to this browser's Django session."""
    if not request.session.session_key:
        request.session.create()
        log_event(f"[SMARTQ] New anonymous browser session created: {request.session.session_key[:8]}...")
    User = get_user_model()
    username = f"smartq_guest_{request.session.session_key}"
    student, created = User.objects.get_or_create(
        username=username,
        defaults={"first_name": f"Guest {request.session.session_key[-4:].upper()}", "email": ""},
    )
    if created:
        student.set_unusable_password()
        student.save(update_fields=["password"])
        log_event(f"[SMARTQ] Synthetic student created: {student.first_name}")
    return student


def home(request):
    return redirect("dashboard")


def register_view(request):
    return redirect("dashboard")


def login_view(request):
    return redirect("dashboard")


def logout_view(request):
    # No login is used. Do not flush the session because it owns the student's tokens.
    return redirect("dashboard")


def _today_tokens():
    today = timezone.localdate()
    return QueueToken.objects.filter(token_date=today)


def _queue_order(queryset):
    return queryset.annotate(
        priority_rank=Case(
            When(priority="HIGH", then=Value(0)),
            default=Value(1),
            output_field=IntegerField(),
        )
    ).order_by("priority_rank", "created_at", "token_number")


def _my_tokens(request):
    ids = request.session.get("smartq_token_ids", [])
    return QueueToken.objects.filter(id__in=ids, token_date=timezone.localdate()).select_related("student")


def _allocate_daily_number(today):
    """Allocate a daily number while serializing writers on the counter row."""
    # get_or_create is safe for the first request because date is unique; the
    # subsequent SELECT FOR UPDATE serializes concurrent MySQL writers.
    counter, _ = DailyTokenCounter.objects.get_or_create(date=today)
    counter = DailyTokenCounter.objects.select_for_update().get(pk=counter.pk)
    existing_max = QueueToken.objects.filter(token_date=today).order_by("-token_number").values_list("token_number", flat=True).first() or 0
    counter.last_number = max(counter.last_number, existing_max) + 1
    counter.save(update_fields=["last_number"])
    return counter.last_number


def dashboard(request):
    my_tokens = _my_tokens(request).order_by("-created_at")
    active = my_tokens.exclude(status__in=["COMPLETED", "CANCELLED"]).first() or my_tokens.first()
    serving = _today_tokens().filter(status="SERVING").order_by("called_at", "created_at").first()
    waiting_count = _today_tokens().filter(status="WAITING").count()
    return render(request, "queueapp/dashboard.html", {
        "my_tokens": my_tokens, "active": active, "serving": serving,
        "waiting_count": waiting_count, "service_choices": QueueToken.SERVICE_CHOICES,
    })


@require_POST
def create_token(request):
    form = TokenForm(request.POST)
    if not form.is_valid():
        log_event(f"[SMARTQ] Invalid token request: {form.errors.as_json()}", "warning")
        messages.error(request, "Please select a valid service and try again.")
        return redirect("dashboard")

    service = form.cleaned_data["service"]
    description = form.cleaned_data["description"].strip()
    lowered = description.casefold()
    priority = "HIGH" if any(term in lowered for term in HIGH_PRIORITY_TERMS) else "NORMAL"
    log_event(f"[SMARTQ] Priority detection: {priority} | service={service}")
    student = get_demo_student(request)
    today = timezone.localdate()

    try:
        with transaction.atomic():
            number = _allocate_daily_number(today)
            token = QueueToken.objects.create(
                token_number=number, token_date=today, student=student,
                service=service, description=description, priority=priority,
            )
    except IntegrityError:
        # Do not silently retry an arbitrary integrity failure with a new number.
        logger.exception("[SMARTQ] Token creation integrity error")
        messages.error(request, "The token could not be generated. Please try again.")
        return redirect("dashboard")

    ids = request.session.get("smartq_token_ids", [])
    if token.id not in ids:
        ids.append(token.id)
    request.session["smartq_token_ids"] = ids
    log_event(
        f"[SMARTQ] Token generated: {token.display_number} | student={student.first_name} | "
        f"service={service} | priority={priority}"
    )
    messages.success(request, f"Your token {token.display_number} has been generated.")
    return redirect("dashboard")


@require_POST
def cancel_token(request, token_id):
    token = _my_tokens(request).filter(pk=token_id).first()
    if token is None:
        log_event(f"[SMARTQ] Rejected cancellation for token id={token_id}: not owned by this browser", "warning")
        raise Http404("Token not found in this browser session.")
    if token.status != "WAITING":
        messages.error(request, "Only waiting tokens can be cancelled.")
    else:
        token.status = "CANCELLED"
        token.save(update_fields=["status"])
        log_event(f"[SMARTQ] Student cancelled own token {token.display_number}")
        messages.success(request, f"Token {token.display_number} cancelled.")
    return redirect("dashboard")



def _student_payload(request):
    mine = list(_my_tokens(request).order_by("-created_at"))
    active = next(
        (t for t in mine if t.status not in ("COMPLETED", "CANCELLED")),
        mine[0] if mine else None
    )

    today = _today_tokens()
    serving = today.filter(status="SERVING").order_by("called_at", "created_at").first()
    waiting = list(_queue_order(today.filter(status="WAITING")))

    active_data = None

    if active:
        ahead_tokens = []

        if active.status == "WAITING":
            active_index = next(
                (i for i, token in enumerate(waiting) if token.id == active.id),
                None
            )

            if active_index is not None:
                ahead_tokens = waiting[:active_index]

            if serving:
                ahead_tokens.insert(0, serving)

        average_times = get_service_average_minutes()

        estimated_minutes = sum(
            average_times.get(token.service, 5)
            for token in ahead_tokens
        )

        active_data = {
            "id": active.id,
            "token": active.display_number,
            "service": active.service,
            "status": active.get_status_display(),
            "raw_status": active.status,
            "priority": active.priority,
            "people_ahead": len(ahead_tokens),
            "estimated_minutes": estimated_minutes,
            "can_cancel": active.status == "WAITING",
        }

    return {
        "serving": serving.display_number if serving else None,
        "serving_priority": serving.priority if serving else None,
        "waiting_count": len(waiting),
        "my_token": active_data,
        "my_tokens": [{
            "id": t.id,
            "token": t.display_number,
            "service": t.service,
            "status": t.get_status_display(),
            "raw_status": t.status,
            "priority": t.priority,
            "created": timezone.localtime(t.created_at).strftime("%I:%M %p"),
            "can_cancel": t.status == "WAITING",
        } for t in mine],
        "updated": timezone.localtime().strftime("%I:%M:%S %p"),
    }


def _student_payload(request):
    mine = list(_my_tokens(request).order_by("-created_at"))

    # Show the latest token, including COMPLETED or CANCELLED.
    active = mine[0] if mine else None

    today = _today_tokens()
    serving = today.filter(status="SERVING").order_by(
        "called_at", "created_at"
    ).first()

    waiting = list(_queue_order(today.filter(status="WAITING")))

    active_data = None

    if active:
        ahead_tokens = []

        if active.status == "WAITING":
            active_index = next(
                (i for i, token in enumerate(waiting) if token.id == active.id),
                None
            )

            if active_index is not None:
                ahead_tokens = waiting[:active_index]

            if serving:
                ahead_tokens.insert(0, serving)

        average_times = get_service_average_minutes()

        estimated_minutes = sum(
            average_times.get(token.service, 5)
            for token in ahead_tokens
        )

        active_data = {
            "id": active.id,
            "token": active.display_number,
            "service": active.service,
            "status": active.get_status_display(),
            "raw_status": active.status,
            "priority": active.priority,
            "people_ahead": len(ahead_tokens),
            "estimated_minutes": estimated_minutes,
            "can_cancel": active.status == "WAITING",
        }

    return {
        "serving": serving.display_number if serving else None,
        "serving_priority": serving.priority if serving else None,
        "waiting_count": len(waiting),
        "my_token": active_data,
        "my_tokens": [{
            "id": t.id,
            "token": t.display_number,
            "service": t.service,
            "status": t.get_status_display(),
            "raw_status": t.status,
            "priority": t.priority,
            "created": timezone.localtime(t.created_at).strftime("%I:%M %p"),
            "can_cancel": t.status == "WAITING",
        } for t in mine],
        "updated": timezone.localtime().strftime("%I:%M:%S %p"),
    }

@require_GET
def queue_status_api(request):
    return JsonResponse(_student_payload(request))


def _admin_filtered_tokens(request, queryset):
    service = request.GET.get("service", "")
    status = request.GET.get("status", "")
    search = request.GET.get("q", "").strip()
    if service in dict(QueueToken.SERVICE_CHOICES):
        queryset = queryset.filter(service=service)
    if status in dict(QueueToken.STATUS_CHOICES):
        queryset = queryset.filter(status=status)
    if search:
        token_text = search.upper().removeprefix("Q")
        query = Q(student__first_name__icontains=search) | Q(student__username__icontains=search)
        if token_text.isdigit():
            query |= Q(token_number=int(token_text))
        queryset = queryset.filter(query)
    return queryset, service, status, search



def _admin_summary(today_tokens):
    stats = {
        "total": today_tokens.count(),
        "waiting": today_tokens.filter(status="WAITING").count(),
        "serving": today_tokens.filter(status="SERVING").count(),
        "completed": today_tokens.filter(status="COMPLETED").count(),
        "cancelled": today_tokens.filter(status="CANCELLED").count(),
    }

    # Service-wise request count
    categories = list(
        today_tokens.values("service")
        .annotate(total=Count("id"))
        .order_by("-total")
    )

    most_requested = (
        categories[0]["service"] if categories else "—"
    )

    least_requested = (
        categories[-1]["service"] if categories else "—"
    )

    # Service-wise completion performance
    service_status_data = list(
        today_tokens.values("service", "status")
        .annotate(total=Count("id"))
    )

    service_performance = {}

    for item in service_status_data:
        service = item["service"]

        if service not in service_performance:
            service_performance[service] = {
                "service": service,
                "total": 0,
                "completed": 0,
            }

        service_performance[service]["total"] += item["total"]

        if item["status"] == "COMPLETED":
            service_performance[service]["completed"] += item["total"]

    service_performance = [
        {
            **item,
            "completion_rate": round(
                item["completed"] * 100 / item["total"]
            ) if item["total"] else 0,
        }
        for item in service_performance.values()
    ]

    # Priority distribution
    priority_data = list(
        today_tokens.values("priority")
        .annotate(total=Count("id"))
        .order_by("priority")
    )

    # Hourly token generation
    token_times = today_tokens.values_list("created_at", flat=True)

    hourly_counts = {}

    for created_at in token_times:
        if created_at:
            hour = timezone.localtime(created_at).hour
            hourly_counts[hour] = hourly_counts.get(hour, 0) + 1

    hourly_data = [
    {
        "label": f"{hour % 12 or 12} {'AM' if hour < 12 else 'PM'}",
        "total": total,
        "hour_number": hour,
    }
    for hour, total in sorted(hourly_counts.items())
]

    peak_hour = (
        max(hourly_counts, key=hourly_counts.get)
        if hourly_counts else None
    )

    peak_hour_label = (
        f"{peak_hour % 12 or 12} {'AM' if peak_hour < 12 else 'PM'}"
        if peak_hour is not None else "—"
    )

    # Average waiting time for tokens that have been called
    called_tokens = today_tokens.filter(
        called_at__isnull=False,
        created_at__isnull=False,
    ).values_list("created_at", "called_at")

    waiting_durations = []

    for created_at, called_at in called_tokens:
        duration = (called_at - created_at).total_seconds()

        if 0 <= duration <= 86400:
            waiting_durations.append(duration)

    average_waiting_minutes = (
        round(sum(waiting_durations) / len(waiting_durations) / 60, 1)
        if waiting_durations else 0
    )

    analytics = {
        "most_requested": most_requested,
        "least_requested": least_requested,
        "pending": stats["waiting"] + stats["serving"],
        "completion_rate": round(
            stats["completed"] * 100 / stats["total"]
        ) if stats["total"] else 0,
        "average_waiting_minutes": average_waiting_minutes,
        "peak_hour": peak_hour_label,
        "peak_hour_label": peak_hour_label,
        "service_performance": service_performance,
        "priority_data": priority_data,
        "hourly_data": hourly_data,
    }

    return stats, categories, analytics


def admin_dashboard(request):
    today_tokens = _today_tokens().select_related("student")
    filtered, service, status, search = _admin_filtered_tokens(request, today_tokens)
    stats, categories, analytics = _admin_summary(today_tokens)
    serving_token = today_tokens.filter(status="SERVING").order_by("called_at", "created_at").first()

    # NEW: Calculate service-wise average processing time
    service_time_data = [
        {"service": service, "minutes": minutes}
        for service, minutes in get_service_average_minutes().items()
    ]

    return render(request, "queueapp/admin_dashboard.html", {
        "tokens": filtered.order_by("created_at", "token_number"),
        "stats": stats,
        "category_data": json.dumps(categories),
        "serving_token": serving_token,
        "analytics": analytics,
        "analytics_data": json.dumps(analytics),
        "service_choices": QueueToken.SERVICE_CHOICES,
        "status_choices": QueueToken.STATUS_CHOICES,
        "selected_service": service,
        "selected_status": status,
        "search_query": search,

        # NEW: Pass average-time data to HTML
        "service_time_data": json.dumps(service_time_data),
    })



def get_service_average_minutes():
    """
    Calculate service-wise average processing time
    using completed tokens from the last 30 days.

    Uses default processing times if fewer than
    the required completed samples are available.
    """

    cutoff_date = timezone.now() - timedelta(days=30)

    completed_tokens = QueueToken.objects.filter(
        status="COMPLETED",
        called_at__isnull=False,
        completed_at__isnull=False,
        completed_at__gte=cutoff_date,
    ).values(
        "service",
        "called_at",
        "completed_at",
    )

    total_seconds = {}
    service_counts = {}

    for token in completed_tokens:

        duration = (
            token["completed_at"] - token["called_at"]
        ).total_seconds()

        # Ignore invalid or unusually long durations
        if duration <= 0 or duration > MAX_SERVICE_DURATION_SECONDS:
            continue

        service = token["service"]

        total_seconds[service] = (
            total_seconds.get(service, 0) + duration
        )

        service_counts[service] = (
            service_counts.get(service, 0) + 1
        )

    average_times = {}

    for service, default_minutes in DEFAULT_SERVICE_MINUTES.items():

        sample_count = service_counts.get(service, 0)

        if sample_count >= MIN_COMPLETED_SAMPLES:

            average_seconds = (
                total_seconds[service] / sample_count
            )

            average_times[service] = max(
                1,
                math.ceil(average_seconds / 60)
            )

        else:
            average_times[service] = default_minutes

    return average_times


@require_GET
def admin_queue_api(request):
    all_tokens = _today_tokens().select_related("student")
    filtered, _, _, _ = _admin_filtered_tokens(request, all_tokens)
    stats, categories, analytics = _admin_summary(all_tokens)

    serving = all_tokens.filter(
        status="SERVING"
    ).order_by("called_at", "created_at").first()

    # Calculate service-wise average processing time
    service_time_data = [
        {"service": service, "minutes": minutes}
        for service, minutes in get_service_average_minutes().items()
    ]

    rows = [{
        "id": t.id,
        "token": t.display_number,
        "student": t.student.first_name or t.student.username,
        "service": t.service,
        "priority": t.priority,
        "status": t.get_status_display(),
        "raw_status": t.status,
        "created": timezone.localtime(t.created_at).strftime("%I:%M %p"),
    } for t in filtered.order_by("created_at", "token_number")]

    return JsonResponse({
        "rows": rows,
        "serving": serving.display_number if serving else None,
        "serving_priority": serving.priority if serving else None,
        "categories": categories,
        "stats": stats,
        "analytics": analytics,
        "service_time_data": service_time_data,
    })


@require_POST
def call_next(request):
    today = timezone.localdate()
    next_token = None
    with transaction.atomic():
        # Lock current and waiting rows. Select the next token before completing
        # the current one so an empty queue does not clear an active service.
        waiting_qs = _queue_order(QueueToken.objects.select_for_update().filter(
            token_date=today, status="WAITING"
        ))
        next_token = waiting_qs.first()
        if next_token:
            now = timezone.now()
            current_tokens = QueueToken.objects.select_for_update().filter(token_date=today, status="SERVING")
            for current in current_tokens:
                current.status = "COMPLETED"
                current.completed_at = now
                current.save(update_fields=["status", "completed_at"])
                log_event(f"[SMARTQ] Auto-completed previously serving token {current.display_number}")
            next_token.status = "SERVING"
            next_token.called_at = now
            next_token.save(update_fields=["status", "called_at"])
    if next_token:
        log_event(f"[SMARTQ] Call Next: now serving {next_token.display_number} (priority={next_token.priority})")
        messages.success(request, f"Now serving {next_token.display_number}.")
    else:
        log_event("[SMARTQ] Call Next requested but the waiting queue is empty")
        messages.info(request, "There are no waiting tokens. The current serving token was left unchanged.")
    return redirect("admin_dashboard")


@require_POST
def update_token_status(request, token_id):
    token = get_object_or_404(_today_tokens(), pk=token_id)
    new_status = request.POST.get("status")
    new_priority = request.POST.get("priority")
    if new_status not in dict(QueueToken.STATUS_CHOICES):
        messages.error(request, "Invalid status.")
        log_event(f"[SMARTQ] Invalid status update for token id={token_id}", "warning")
        return redirect("admin_dashboard")
    if new_priority and new_priority not in dict(QueueToken.PRIORITY_CHOICES):
        messages.error(request, "Invalid priority.")
        return redirect("admin_dashboard")

    now = timezone.now()
    with transaction.atomic():
        token = QueueToken.objects.select_for_update().get(pk=token.pk)
        if new_status == "SERVING":
            QueueToken.objects.select_for_update().filter(
                token_date=timezone.localdate(), status="SERVING"
            ).exclude(pk=token.pk).update(status="COMPLETED", completed_at=now)
            token.called_at = now
            token.completed_at = None
        elif new_status == "COMPLETED":
            token.completed_at = now
        elif new_status in ("WAITING", "CANCELLED"):
            token.completed_at = None
            if new_status == "WAITING":
                token.called_at = None
        token.status = new_status
        if new_priority:
            token.priority = new_priority
        token.save()
    log_event(f"[SMARTQ] Token update: {token.display_number} -> {new_status}, priority={token.priority}")
    messages.success(request, f"Token {token.display_number} updated.")
    return redirect("admin_dashboard")


@require_GET
def export_csv(request):
    tokens = _today_tokens().select_related("student").order_by("token_number")
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="smartq-queue-{timezone.localdate()}.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(["Token", "Student", "Service", "Description", "Priority", "Status", "Created At", "Called At", "Completed At"])
    for token in tokens:
        writer.writerow([
            token.display_number, token.student.first_name or token.student.username,
            token.service, token.description, token.priority, token.get_status_display(),
            timezone.localtime(token.created_at).strftime("%Y-%m-%d %H:%M:%S"),
            timezone.localtime(token.called_at).strftime("%Y-%m-%d %H:%M:%S") if token.called_at else "",
            timezone.localtime(token.completed_at).strftime("%Y-%m-%d %H:%M:%S") if token.completed_at else "",
        ])
    log_event(f"[SMARTQ] CSV export generated for {tokens.count()} daily tokens")
    return response
