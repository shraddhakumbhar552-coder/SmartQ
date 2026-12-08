from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from queueapp.models import QueueToken, DailyTokenCounter


SAMPLES = [
    ("Aarav Patil", "Bonafide Certificate", "NORMAL", "WAITING", "Bonafide for scholarship application"),
    ("Isha Sharma", "Fee Related", "NORMAL", "WAITING", "Fee receipt query"),
    ("Rohan Jadhav", "Leaving Certificate", "HIGH", "WAITING", "Urgent leaving certificate request"),
    ("Ananya Kulkarni", "Admission Enquiry", "NORMAL", "SERVING", "Admission process enquiry"),
    ("Vihaan Deshmukh", "Other", "NORMAL", "COMPLETED", "General office enquiry"),
    ("Sara Khan", "Bonafide Certificate", "NORMAL", "WAITING", "Bonafide for bank documentation"),
    ("Aditya More", "Fee Related", "NORMAL", "COMPLETED", "Fee payment confirmation"),
    ("Meera Joshi", "Admission Enquiry", "HIGH", "WAITING", "Emergency admission document correction"),
    ("Kabir Shaikh", "Leaving Certificate", "NORMAL", "CANCELLED", "Leaving certificate enquiry"),
    ("Riya Pawar", "Bonafide Certificate", "NORMAL", "WAITING", "Certificate request"),
    ("Om Bhosale", "Other", "NORMAL", "COMPLETED", "Office information request"),
    ("Sana Qureshi", "Fee Related", "HIGH", "WAITING", "Accessibility support for fee counter"),
    ("Neha Desai", "Leaving Certificate", "NORMAL", "WAITING", "Transfer documentation"),
]


class Command(BaseCommand):
    help = "Create 13 synthetic SmartQ demo tokens for today without duplicating existing demo records."

    def handle(self, *args, **options):
        today = timezone.localdate()
        User = get_user_model()
        created_count = 0
        now_local = timezone.localtime()
        midnight = now_local.replace(hour=0, minute=0, second=0, microsecond=0)

        with transaction.atomic():
            counter, _ = DailyTokenCounter.objects.get_or_create(date=today)
            counter = DailyTokenCounter.objects.select_for_update().get(pk=counter.pk)
            today_tokens = QueueToken.objects.filter(token_date=today)
            current_max = today_tokens.order_by("-token_number").values_list("token_number", flat=True).first() or 0
            counter.last_number = max(counter.last_number, current_max)
            last_created = today_tokens.aggregate(last_created=Max("created_at"))["last_created"]
            if last_created:
                base_time = timezone.localtime(last_created) + timedelta(seconds=1)
                step = timedelta(seconds=1)
            else:
                base_time = midnight
                step = max(now_local - midnight, timedelta(minutes=1)) / (len(SAMPLES) + 1)

            for index, (name, service, priority, status, description) in enumerate(SAMPLES, start=1):
                username = f"smartq_demo_{today:%Y%m%d}_{index:02d}"
                student, user_created = User.objects.get_or_create(
                    username=username,
                    defaults={"first_name": name, "email": ""},
                )
                if user_created:
                    student.set_unusable_password()
                    student.save(update_fields=["password"])
                exists = QueueToken.objects.filter(
                    student=student, is_demo=True, token_date=today
                ).exists()
                if exists:
                    continue
                counter.last_number += 1
                created_at = base_time + step * index
                QueueToken.objects.create(
                    token_number=counter.last_number,
                    token_date=today,
                    student=student,
                    service=service,
                    description=description,
                    priority=priority,
                    status=status,
                    created_at=created_at,
                    is_demo=True,
                    called_at=created_at if status in ("SERVING", "COMPLETED") else None,
                    completed_at=created_at if status == "COMPLETED" else None,
                )
                created_count += 1
                self.stdout.write(f"Created Q{counter.last_number:03d} | {name} | {service} | {priority} | {status}")
            counter.save(update_fields=["last_number"])

        self.stdout.write(self.style.SUCCESS(
            f"Seed complete: {created_count} new demo token(s); existing records were preserved."
        ))
