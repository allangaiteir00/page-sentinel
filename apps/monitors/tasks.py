"""Tasks Celery do app monitors."""
from __future__ import annotations

import logging

from celery import shared_task
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def run_monitor_check(self, monitor_id: str) -> dict:
    """
    Task responsável por verificar um monitor específico.

    Args:
        monitor_id: UUID do monitor a verificar.

    Returns:
        Dict com resultado: changed (bool), error (str|None).
    """
    from apps.monitors.services import run_check

    try:
        change = run_check(monitor_id=monitor_id)
        return {
            "monitor_id": monitor_id,
            "changed": change is not None,
            "change_id": str(change.id) if change else None,
            "checked_at": timezone.now().isoformat(),
        }
    except Exception as exc:
        logger.error("Erro na task run_monitor_check(%s): %s", monitor_id, exc)
        raise self.retry(exc=exc, countdown=60)


@shared_task
def check_pending_monitors() -> dict:
    """
    Task periódica (executada a cada 30s pelo Celery Beat) que identifica
    todos os monitors com verificação vencida e dispara tasks individuais.

    Returns:
        Dict com quantidade de monitors enfileirados.
    """
    from apps.monitors.models import Monitor
    from django.utils import timezone
    from datetime import timedelta

    now = timezone.now()

    # Monitors aguardando primeiro check
    pending_first = Monitor.objects.filter(is_active=True, last_checked_at__isnull=True)

    # Monitors com check vencido (usando Python para compatibilidade cross-DB)
    scheduled = Monitor.objects.filter(is_active=True, last_checked_at__isnull=False)

    count = 0

    for monitor in pending_first:
        run_monitor_check.delay(str(monitor.id))
        count += 1

    for monitor in scheduled:
        elapsed = (now - monitor.last_checked_at).total_seconds()
        if elapsed >= monitor.interval_seconds:
            run_monitor_check.delay(str(monitor.id))
            count += 1

    logger.info("check_pending_monitors: %s monitors enfileirados.", count)
    return {"enqueued": count, "checked_at": now.isoformat()}
