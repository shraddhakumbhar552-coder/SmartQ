from django.contrib import admin
from .models import QueueToken, DailyTokenCounter


@admin.register(QueueToken)
class QueueTokenAdmin(admin.ModelAdmin):
    list_display = ("display_number", "student", "service", "priority", "status", "token_date", "created_at", "is_demo")
    list_filter = ("token_date", "status", "priority", "service", "is_demo")
    search_fields = ("token_number", "student__username", "student__first_name", "description")
    list_editable = ("priority", "status")
    readonly_fields = ("created_at", "called_at", "completed_at")


@admin.register(DailyTokenCounter)
class DailyTokenCounterAdmin(admin.ModelAdmin):
    list_display = ("date", "last_number")
    readonly_fields = ("date", "last_number")
