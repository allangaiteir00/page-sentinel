"""Serializers DRF do app monitors."""
from __future__ import annotations

from rest_framework import serializers

from apps.monitors.diff import diff_stats
from apps.monitors.models import Monitor, MonitorChange


class MonitorSerializer(serializers.ModelSerializer):
    """Serializer completo do Monitor (leitura)."""

    interval_display = serializers.ReadOnlyField()
    display_name = serializers.ReadOnlyField()
    status_display = serializers.SerializerMethodField()
    changes_count = serializers.SerializerMethodField()

    class Meta:
        model = Monitor
        fields = [
            "id",
            "url",
            "name",
            "display_name",
            "interval_seconds",
            "interval_display",
            "status",
            "status_display",
            "has_change",
            "last_checked_at",
            "is_active",
            "changes_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "status", "has_change", "last_checked_at", "created_at", "updated_at"]

    def get_status_display(self, obj: Monitor) -> str:
        return obj.get_status_display()

    def get_changes_count(self, obj: Monitor) -> int:
        return obj.changes.count()


class MonitorCreateSerializer(serializers.ModelSerializer):
    """Serializer para criação de Monitor (escrita)."""

    class Meta:
        model = Monitor
        fields = ["url", "name", "interval_seconds"]

    def validate_interval_seconds(self, value: int) -> int:
        if value < 30:
            raise serializers.ValidationError("O intervalo mínimo é de 30 segundos.")
        return value


class MonitorChangeSerializer(serializers.ModelSerializer):
    """Serializer do MonitorChange com stats do diff."""

    monitor_url = serializers.ReadOnlyField(source="monitor.url")
    monitor_name = serializers.ReadOnlyField(source="monitor.display_name")
    diff_stats = serializers.SerializerMethodField()

    class Meta:
        model = MonitorChange
        fields = [
            "id",
            "monitor",
            "monitor_url",
            "monitor_name",
            "diff_content",
            "diff_stats",
            "detected_at",
        ]
        read_only_fields = fields

    def get_diff_stats(self, obj: MonitorChange) -> dict[str, int]:
        return diff_stats(obj.diff_content)


class MonitorChangeDiffSerializer(serializers.ModelSerializer):
    """Serializer detalhado de uma mudança com HTMLs completos."""

    diff_stats = serializers.SerializerMethodField()
    monitor_name = serializers.ReadOnlyField(source="monitor.display_name")

    class Meta:
        model = MonitorChange
        fields = [
            "id",
            "monitor",
            "monitor_name",
            "old_html",
            "new_html",
            "diff_content",
            "diff_stats",
            "detected_at",
        ]
        read_only_fields = fields

    def get_diff_stats(self, obj: MonitorChange) -> dict[str, int]:
        return diff_stats(obj.diff_content)
