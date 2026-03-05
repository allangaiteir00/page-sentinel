"""Seletores de leitura do domínio de monitoramento."""
from __future__ import annotations

from typing import TYPE_CHECKING

from django.db.models import QuerySet

from apps.monitors.models import Monitor, MonitorChange

if TYPE_CHECKING:
    from django.contrib.auth.models import AbstractBaseUser


def list_monitors(*, user: "AbstractBaseUser") -> QuerySet[Monitor]:
    """Retorna todos os monitors ativos do usuário, ordenados por data."""
    return Monitor.objects.filter(user=user, is_active=True).select_related("user")


def get_monitor(*, monitor_id: str, user: "AbstractBaseUser") -> Monitor:
    """
    Retorna um monitor específico do usuário.

    Raises:
        Monitor.DoesNotExist: Se não encontrado.
    """
    return Monitor.objects.get(id=monitor_id, user=user)


def list_changes(*, monitor: Monitor) -> QuerySet[MonitorChange]:
    """Retorna o histórico de changes de um monitor, mais recente primeiro."""
    return MonitorChange.objects.filter(monitor=monitor).order_by("-detected_at")


def get_change(*, change_id: str, user: "AbstractBaseUser") -> MonitorChange:
    """
    Retorna um MonitorChange garantindo que pertence ao usuário autenticado.

    Raises:
        MonitorChange.DoesNotExist: Se não encontrado.
    """
    return MonitorChange.objects.select_related("monitor__user").get(
        id=change_id,
        monitor__user=user,
    )


def list_pending_monitors() -> QuerySet[Monitor]:
    """
    Retorna monitors que precisam ser verificados agora.
    Usado pela task Celery para determinar quais monitors executar.
    """
    from django.utils import timezone
    from django.db.models import ExpressionWrapper, DurationField, F
    from datetime import timedelta

    now = timezone.now()

    return Monitor.objects.filter(is_active=True).exclude(
        # Exclui monitors verificados recentemente (dentro do intervalo)
        last_checked_at__isnull=False,
        last_checked_at__gt=now - timedelta(seconds=1),
    ).filter(
        # Sem verificação prévia OU com verificação vencida
        last_checked_at__isnull=True
    ) | Monitor.objects.filter(is_active=True).extra(
        where=["EXTRACT(EPOCH FROM (NOW() - last_checked_at)) >= interval_seconds"],
    )
