from django.conf import settings
from django.db import models
from django.utils import timezone


class DailyTokenCounter(models.Model):
    """One locked counter row per campus date for safe daily numbering."""
    date = models.DateField(unique=True)
    last_number = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.date}: {self.last_number}"


class QueueToken(models.Model):
    SERVICE_CHOICES = [
        ("Bonafide Certificate", "Bonafide Certificate"),
        ("Leaving Certificate", "Leaving Certificate"),
        ("Admission Enquiry", "Admission Enquiry"),
        ("Fee Related", "Fee Related"),
        ("Other", "Other"),
    ]
    STATUS_CHOICES = [
        ("WAITING", "Waiting"),
        ("SERVING", "Serving"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]
    PRIORITY_CHOICES = [("NORMAL", "Normal"), ("HIGH", "High")]

    token_number = models.PositiveIntegerField()
    token_date = models.DateField(default=timezone.localdate, db_index=True)
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="queue_tokens")
    service = models.CharField(max_length=40, choices=SERVICE_CHOICES)
    description = models.CharField(max_length=250, blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="WAITING")
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="NORMAL")
    created_at = models.DateTimeField(default=timezone.now)
    called_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    is_demo = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["created_at", "token_number"]
        constraints = [
            models.UniqueConstraint(fields=["token_date", "token_number"], name="unique_token_per_campus_day"),
        ]
        indexes = [
            models.Index(fields=["status", "priority", "created_at"], name="queueapp_que_status_6bb12d_idx"),
        ]

    def __str__(self):
        return f"{self.display_number} - {self.student.username}"

    @property
    def display_number(self):
        return f"Q{self.token_number:03d}"
