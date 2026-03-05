"""Admin do app notifications."""
from django.contrib import admin

from apps.notifications.models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ["user", "monitor", "is_read", "created_at"]
    list_filter = ["is_read"]
    search_fields = ["user__username", "message"]
    readonly_fields = ["id", "created_at", "updated_at"]
