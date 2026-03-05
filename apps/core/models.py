"""Models base reutilizáveis."""
from __future__ import annotations

import uuid

from django.db import models


class BaseModel(models.Model):
    """Model abstrato com UUID como PK e timestamps automáticos."""

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    class Meta:
        abstract = True
