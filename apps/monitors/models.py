"""Models do domínio de monitoramento."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.models import BaseModel

User = get_user_model()


class MonitorStatus(models.TextChoices):
    PENDING = "pending", _("Aguardando primeiro check")
    ACTIVE = "active", _("Ativo — sem mudanças")
    CHANGED = "changed", _("Mudança detectada")
    ERROR = "error", _("Erro ao verificar")


class MonitorMode(models.TextChoices):
    TEXT = "text", "Texto Visível"
    JSON = "json", "JSON / API"

class Monitor(BaseModel):
    """Representa um site monitorado com intervalo de verificação."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="monitors",
        verbose_name="Usuário",
    )
    url = models.URLField(max_length=2000, verbose_name="URL")
    name = models.CharField(max_length=255, blank=True, default="", verbose_name="Nome")
    interval_seconds = models.PositiveIntegerField(
        default=60,
        verbose_name="Intervalo (segundos)",
        help_text="Com que frequência (em segundos) o site será verificado.",
    )
    mode = models.CharField(
        max_length=10,
        choices=MonitorMode.choices,
        default=MonitorMode.TEXT,
        verbose_name="Modo de monitoramento",
        help_text="Texto Visível: captura o que o usuário vê. JSON/API: compara o response JSON bruto de uma API.",
    )
    status = models.CharField(
        max_length=20,
        choices=MonitorStatus.choices,
        default=MonitorStatus.PENDING,
        verbose_name="Status",
    )
    initial_html = models.TextField(blank=True, default="", verbose_name="Snapshot inicial")
    last_html = models.TextField(blank=True, default="", verbose_name="Último snapshot capturado")
    last_checked_at = models.DateTimeField(null=True, blank=True, verbose_name="Última verificação")
    has_change = models.BooleanField(default=False, verbose_name="Tem mudança?")
    is_active = models.BooleanField(default=True, verbose_name="Ativo?")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Monitor"
        verbose_name_plural = "Monitors"
        indexes = [
            models.Index(fields=["user", "status"]),
            models.Index(fields=["user", "is_active"]),
            models.Index(fields=["last_checked_at"]),
        ]

    def __str__(self) -> str:
        label = self.name or self.url
        return f"{label} [{self.get_status_display()}]"

    @property
    def display_name(self) -> str:
        """Retorna nome amigável do monitor."""
        return self.name or self.url

    @property
    def interval_display(self) -> str:
        """Retorna o intervalo em formato legível."""
        seconds = self.interval_seconds
        if seconds < 60:
            return f"{seconds}s"
        minutes = seconds // 60
        if minutes < 60:
            return f"{minutes}min"
        hours = minutes // 60
        return f"{hours}h"


class MonitorChange(BaseModel):
    """Registra uma mudança detectada em um monitor."""

    monitor = models.ForeignKey(
        Monitor,
        on_delete=models.CASCADE,
        related_name="changes",
        verbose_name="Monitor",
    )
    old_html = models.TextField(verbose_name="HTML anterior")
    new_html = models.TextField(verbose_name="Novo HTML")
    diff_content = models.TextField(verbose_name="Diff (unified format)")
    detected_at = models.DateTimeField(auto_now_add=True, verbose_name="Detectado em")

    class Meta:
        ordering = ["-detected_at"]
        verbose_name = "Mudança"
        verbose_name_plural = "Mudanças"

    def __str__(self) -> str:
        return f"Mudança em {self.monitor.display_name} — {self.detected_at:%d/%m/%Y %H:%M}"
