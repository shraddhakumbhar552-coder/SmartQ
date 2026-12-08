from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from django.core.management import call_command

from .models import QueueToken, DailyTokenCounter


class SmartQWorkflowTests(TestCase):
    def create_token(self, service="Bonafide Certificate", description=""):
        return self.client.post(reverse("create_token"), {"service": service, "description": description})

    def test_student_can_create_token_without_login(self):
        response = self.create_token()
        self.assertEqual(response.status_code, 302)
        token = QueueToken.objects.get()
        self.assertEqual(token.token_number, 1)
        self.assertEqual(token.token_date, timezone.localdate())
        self.assertEqual(token.priority, "NORMAL")
        self.assertIn(token.id, self.client.session["smartq_token_ids"])

    def test_urgent_keyword_sets_high_priority(self):
        self.create_token("Fee Related", "Emergency fee issue")
        self.assertEqual(QueueToken.objects.get().priority, "HIGH")

    def test_daily_numbering_increments_and_is_unique(self):
        self.create_token()
        self.create_token("Other", "Second request")
        self.assertEqual(list(QueueToken.objects.order_by("token_number").values_list("token_number", flat=True)), [1, 2])
        self.assertEqual(DailyTokenCounter.objects.get(date=timezone.localdate()).last_number, 2)

    def test_student_cannot_cancel_another_browser_token(self):
        owner = Client()
        owner.post(reverse("create_token"), {"service": "Other", "description": ""})
        token = QueueToken.objects.get()
        response = Client().post(reverse("cancel_token", args=[token.pk]))
        self.assertEqual(response.status_code, 404)
        token.refresh_from_db()
        self.assertEqual(token.status, "WAITING")

    def test_student_can_cancel_own_waiting_token(self):
        self.create_token("Other", "")
        token = QueueToken.objects.get()
        response = self.client.post(reverse("cancel_token", args=[token.pk]))
        self.assertEqual(response.status_code, 302)
        token.refresh_from_db()
        self.assertEqual(token.status, "CANCELLED")

    def test_student_api_returns_history_and_priority_order_position(self):
        self.create_token("Other", "normal request")
        self.create_token("Fee Related", "urgent request")
        data = self.client.get(reverse("queue_status_api")).json()
        self.assertEqual(len(data["my_tokens"]), 2)
        self.assertEqual(data["my_token"]["priority"], "HIGH")

    def test_call_next_prefers_high_priority_and_completes_previous(self):
        User = get_user_model()
        today = timezone.localdate()
        now = timezone.now()
        serving_user = User.objects.create_user(username="serving_test")
        normal_user = User.objects.create_user(username="normal_test")
        high_user = User.objects.create_user(username="high_test")
        QueueToken.objects.create(token_number=1, token_date=today, student=serving_user, service="Other", status="SERVING", created_at=now - timedelta(minutes=2))
        normal = QueueToken.objects.create(token_number=2, token_date=today, student=normal_user, service="Fee Related", priority="NORMAL", created_at=now - timedelta(minutes=1))
        high = QueueToken.objects.create(token_number=3, token_date=today, student=high_user, service="Admission Enquiry", priority="HIGH", created_at=now)
        self.client.post(reverse("call_next"))
        high.refresh_from_db()
        normal.refresh_from_db()
        self.assertEqual(high.status, "SERVING")
        self.assertEqual(normal.status, "WAITING")
        self.assertEqual(QueueToken.objects.get(token_number=1).status, "COMPLETED")

    def test_empty_call_next_does_not_complete_current_serving(self):
        User = get_user_model()
        token = QueueToken.objects.create(token_number=1, token_date=timezone.localdate(), student=User.objects.create_user(username="only_serving"), service="Other", status="SERVING")
        self.client.post(reverse("call_next"))
        token.refresh_from_db()
        self.assertEqual(token.status, "SERVING")

    def test_admin_dashboard_api_and_csv_are_public(self):
        self.assertEqual(self.client.get(reverse("admin_dashboard")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin_queue_api")).status_code, 200)
        response = self.client.get(reverse("export_csv"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])


    def test_demo_seed_is_idempotent_and_reset_preserves_real_tokens(self):
        call_command("seed_demo_data", verbosity=0)
        first_count = QueueToken.objects.filter(is_demo=True, token_date=timezone.localdate()).count()
        call_command("seed_demo_data", verbosity=0)
        second_count = QueueToken.objects.filter(is_demo=True, token_date=timezone.localdate()).count()
        self.assertEqual(first_count, 13)
        self.assertEqual(second_count, 13)

        self.create_token("Other", "real student token")
        real_token = QueueToken.objects.filter(is_demo=False).get()
        call_command("reset_demo_data", verbosity=0)
        self.assertFalse(QueueToken.objects.filter(is_demo=True).exists())
        self.assertTrue(QueueToken.objects.filter(pk=real_token.pk).exists())

    def test_admin_can_update_status_and_priority(self):
        self.create_token()
        token = QueueToken.objects.get()
        response = self.client.post(reverse("update_token_status", args=[token.pk]), {
            "status": "COMPLETED", "priority": "HIGH",
        })
        self.assertEqual(response.status_code, 302)
        token.refresh_from_db()
        self.assertEqual(token.status, "COMPLETED")
        self.assertEqual(token.priority, "HIGH")
