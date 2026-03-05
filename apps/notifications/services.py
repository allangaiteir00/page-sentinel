"""Serviços do app notifications."""
from __future__ import annotations

from typing import TYPE_CHECKING

from django.db import transaction

from apps.notifications.models import Notification

if TYPE_CHECKING:
    from django.contrib.auth.models import AbstractBaseUser
    from apps.monitors.models import Monitor


@transaction.atomic
def create_notification(
    *,
    user: "AbstractBaseUser",
    message: str,
    monitor: "Monitor | None" = None,
) -> Notification:
    """Cria uma nova notificação para o usuário."""
    return Notification.objects.create(user=user, monitor=monitor, message=message)


@transaction.atomic
def mark_notification_read(*, notification_id: str, user: "AbstractBaseUser") -> Notification:
    """Marca uma notificação como lida."""
    notification = Notification.objects.get(id=notification_id, user=user)
    notification.is_read = True
    notification.save(update_fields=["is_read", "updated_at"])
    return notification


@transaction.atomic
def mark_all_read(*, user: "AbstractBaseUser") -> int:
    """Marca todas as notificações do usuário como lidas. Retorna o total atualizado."""
    return Notification.objects.filter(user=user, is_read=False).update(is_read=True)
