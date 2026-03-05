"""Exceções base do domínio."""
from __future__ import annotations


class DomainException(Exception):
    """Exceção base para erros de domínio de negócio."""

    default_message = "Ocorreu um erro de domínio."

    def __init__(self, message: str = "") -> None:
        super().__init__(message or self.default_message)
