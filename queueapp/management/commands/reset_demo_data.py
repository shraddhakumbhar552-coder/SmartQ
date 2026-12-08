from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from queueapp.models import QueueToken, DailyTokenCounter


class Command(BaseCommand):
    help = "Delete only synthetic SmartQ demo tokens and safely resynchronise today's counter."

    def handle(self, *args, **options):
        today = timezone.localdate()
        User = get_user_model()
        with transaction.atomic():
            demo_users = User.objects.filter(username__startswith="smartq_demo_")
            deleted_tokens, _ = QueueToken.objects.filter(is_demo=True).delete()
            # Delete only reserved demo identities after their demo tokens are gone.
            # Remove only demo identities that no longer own any token. This
            # avoids cascading into a non-demo record if one was ever attached.
            demo_users.filter(queue_tokens__isnull=True).delete()
            max_today = QueueToken.objects.filter(token_date=today).order_by("-token_number").values_list("token_number", flat=True).first() or 0
            DailyTokenCounter.objects.update_or_create(date=today, defaults={"last_number": max_today})
        self.stdout.write(self.style.SUCCESS(
            f"Reset complete: removed {deleted_tokens} demo-related database record(s). "
            f"Today's counter now continues after Q{max_today:03d}; non-demo tokens were preserved."
        ))
