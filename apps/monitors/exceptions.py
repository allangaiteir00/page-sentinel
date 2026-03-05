"""Exceções de domínio do app monitors."""
from __future__ import annotations

from apps.core.exceptions import DomainException


class MonitorNotFoundException(DomainException):
    """Monitor não encontrado ou sem permissão de acesso."""
    default_message = "Monitor não encontrado."


class MonitorAlreadyActiveException(DomainException):
    """Monitor já está ativo sem mudanças."""
    default_message = "O monitor já está ativo sem mudanças pendentes."


class ScraperException(DomainException):
    """Erro ao realizar scraping da URL."""
    default_message = "Não foi possível acessar a URL do monitor."


class InvalidIntervalException(DomainException):
    """Intervalo de monitoramento inválido."""
    default_message = "O intervalo mínimo é de 30 segundos."
