"""Inicializa o app Celery ao importar o pacote config."""
from .celery import app as celery_app

__all__ = ("celery_app",)
