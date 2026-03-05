"""Admin do app monitors."""
from __future__ import annotations

from django.contrib import admin

from apps.monitors.models import Monitor, MonitorChange


@admin.register(Monitor)
class MonitorAdmin(admin.ModelAdmin):
    list_display = ["display_name", "user", "url", "status", "interval_display", "last_checked_at", "has_change"]
    list_filter = ["status", "has_change", "is_active"]
    search_fields = ["url", "name", "user__email"]
    readonly_fields = ["id", "initial_html", "last_html", "last_checked_at", "created_at", "updated_at"]
    ordering = ["-created_at"]


@admin.register(MonitorChange)
class MonitorChangeAdmin(admin.ModelAdmin):
    list_display = ["monitor", "detected_at"]
    list_filter = ["monitor"]
    readonly_fields = ["id", "monitor", "old_html", "new_html", "diff_content", "detected_at"]
    ordering = ["-detected_at"]
