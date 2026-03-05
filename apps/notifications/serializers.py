"""Serializers do app notifications."""
from __future__ import annotations

from rest_framework import serializers

from apps.notifications.models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer completo de Notification."""

    monitor_url = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = ["id", "monitor", "monitor_url", "message", "is_read", "created_at"]
        read_only_fields = fields

    def get_monitor_url(self, obj: Notification) -> str | None:
        return obj.monitor.url if obj.monitor else None
