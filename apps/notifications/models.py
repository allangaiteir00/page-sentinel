"""Model de notificações."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db import models

from apps.core.models import BaseModel
from apps.monitors.models import Monitor

User = get_user_model()


class Notification(BaseModel):
    """Representa uma notificação de mudança para o usuário."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notifications",
        verbose_name="Usuário",
    )
    monitor = models.ForeignKey(
        Monitor,
        on_delete=models.CASCADE,
        related_name="notifications",
        verbose_name="Monitor",
        null=True,
        blank=True,
    )
    message = models.TextField(verbose_name="Mensagem")
    is_read = models.BooleanField(default=False, verbose_name="Lida?")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Notificação"
        verbose_name_plural = "Notificações"
        indexes = [
            models.Index(fields=["user", "is_read"]),
        ]

    def __str__(self) -> str:
        return f"Notif para {self.user} — {'lida' if self.is_read else 'não lida'}"
