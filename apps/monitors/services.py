"""Serviços de negócio do domínio de monitoramento."""
from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from django.db import transaction
from django.utils import timezone

from apps.monitors.diff import compute_diff, htmls_are_equal
from apps.monitors.exceptions import (
    InvalidIntervalException,
    MonitorNotFoundException,
    ScraperException,
)
from apps.monitors.models import Monitor, MonitorChange, MonitorStatus
from apps.monitors.scraper import fetch_html, fetch_json

if TYPE_CHECKING:
    from django.contrib.auth.models import AbstractBaseUser

logger = logging.getLogger(__name__)

_MINIMUM_INTERVAL_SECONDS = 30


@transaction.atomic
def create_monitor(
    *,
    url: str,
    interval_seconds: int,
    user: "AbstractBaseUser",
    name: str = "",
    mode: str = "html",
) -> Monitor:
    """
    Cria um novo monitor para o usuário autenticado.

    Args:
        url: URL da página a ser monitorada.
        interval_seconds: Frequência de verificação em segundos.
        user: Usuário proprietário do monitor.
        name: Nome amigável opcional.

    Returns:
        Instância de Monitor criada.

    Raises:
        InvalidIntervalException: Se o intervalo for menor que 30 segundos.
    """
    if interval_seconds < _MINIMUM_INTERVAL_SECONDS:
        raise InvalidIntervalException(
            f"O intervalo mínimo é de {_MINIMUM_INTERVAL_SECONDS} segundos."
        )

    return Monitor.objects.create(
        user=user,
        url=url,
        name=name,
        interval_seconds=interval_seconds,
        mode=mode,
        status=MonitorStatus.PENDING,
    )


@transaction.atomic
def delete_monitor(*, monitor_id: str, user: "AbstractBaseUser") -> None:
    """
    Deleta um monitor do usuário.

    Raises:
        MonitorNotFoundException: Se não encontrar o monitor do usuário.
    """
    monitor = _get_owned_monitor(monitor_id=monitor_id, user=user)
    monitor.delete()


@transaction.atomic
def reset_monitor_status(*, monitor_id: str, user: "AbstractBaseUser") -> Monitor:
    """
    Reseta o status de mudança do monitor, limpando has_change e o histórico de diff.

    Returns:
        Monitor atualizado.

    Raises:
        MonitorNotFoundException: Se não encontrar o monitor.
    """
    monitor = _get_owned_monitor(monitor_id=monitor_id, user=user)
    monitor.has_change = False
    monitor.status = MonitorStatus.ACTIVE if monitor.initial_html else MonitorStatus.PENDING
    monitor.save(update_fields=["has_change", "status", "updated_at"])
    return monitor


def run_check(*, monitor_id: str) -> MonitorChange | None:
    """
    Executa uma verificação manual ou periódica do monitor.

    Compara o HTML atual com o último HTML armazenado. Se houver diferença,
    cria um MonitorChange, atualiza o monitor e dispara notificação.

    Args:
        monitor_id: UUID do monitor.

    Returns:
        MonitorChange se houve mudança, None se sem alteração.
    """
    try:
        monitor = Monitor.objects.get(id=monitor_id, is_active=True)
    except Monitor.DoesNotExist:
        logger.warning("Monitor %s não encontrado para verificação.", monitor_id)
        return None

    logger.info("Verificando monitor: %s", monitor.display_name)

    # Pausa automática: se já detectou uma mudança, aguarda o usuário resolver
    if monitor.has_change:
        logger.info(
            "Monitor %s pausado — mudança pendente de confirmação.",
            monitor.display_name,
        )
        return None

    try:
        if monitor.mode == "json":
            current_html = fetch_json(monitor.url)
        else:
            current_html = fetch_html(monitor.url, text_only=(monitor.mode == "text"))
    except ScraperException as exc:
        _mark_monitor_error(monitor=monitor, error=str(exc))
        return None

    now = timezone.now()

    # Primeiro check — salva o HTML inicial
    if not monitor.initial_html:
        monitor.initial_html = current_html
        monitor.last_html = current_html
        monitor.last_checked_at = now
        monitor.status = MonitorStatus.ACTIVE
        monitor.save(update_fields=["initial_html", "last_html", "last_checked_at", "status", "updated_at"])
        logger.info("HTML inicial salvo para %s.", monitor.display_name)
        return None

    # HTML igual → sem mudança
    if htmls_are_equal(monitor.last_html, current_html):
        monitor.last_checked_at = now
        monitor.save(update_fields=["last_checked_at", "updated_at"])
        return None

    # Mudança detectada
    return _register_change(monitor=monitor, new_html=current_html, now=now)


@transaction.atomic
def _register_change(
    *,
    monitor: Monitor,
    new_html: str,
    now: object,
) -> MonitorChange:
    """Registra a mudança, atualiza o monitor e cria notificação."""
    diff_text = compute_diff(monitor.last_html, new_html)

    change = MonitorChange.objects.create(
        monitor=monitor,
        old_html=monitor.last_html,
        new_html=new_html,
        diff_content=diff_text,
    )

    monitor.last_html = new_html
    monitor.last_checked_at = now
    monitor.has_change = True
    monitor.status = MonitorStatus.CHANGED
    monitor.save(update_fields=["last_html", "last_checked_at", "has_change", "status", "updated_at"])

    # Notifica o usuário
    _notify_change(monitor=monitor, change=change)

    logger.info("Mudança detectada em %s — change #%s", monitor.display_name, change.id)
    return change


def _mark_monitor_error(*, monitor: Monitor, error: str) -> None:
    """Marca o monitor com status de erro após falha de scraping."""
    monitor.status = MonitorStatus.ERROR
    monitor.last_checked_at = timezone.now()
    monitor.save(update_fields=["status", "last_checked_at", "updated_at"])
    logger.error("Erro no monitor %s: %s", monitor.display_name, error)


def _get_owned_monitor(*, monitor_id: str, user: "AbstractBaseUser") -> Monitor:
    """Obtém um monitor garantindo que pertence ao usuário."""
    try:
        return Monitor.objects.get(id=monitor_id, user=user)
    except Monitor.DoesNotExist:
        raise MonitorNotFoundException()


def _notify_change(*, monitor: Monitor, change: MonitorChange) -> None:
    """Cria notificação para o dono do monitor."""
    from apps.notifications.services import create_notification

    create_notification(
        user=monitor.user,
        monitor=monitor,
        message=f'Mudança detectada em "{monitor.display_name}". Clique para ver o diff.',
    )
