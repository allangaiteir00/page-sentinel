"""Permissões customizadas do app monitors."""
from __future__ import annotations

from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from apps.monitors.models import Monitor


class IsMonitorOwner(BasePermission):
    """Garante que apenas o dono do monitor pode acessá-lo."""

    message = "Você não tem permissão para acessar este monitor."

    def has_object_permission(self, request: Request, view: APIView, obj: Monitor) -> bool:
        return obj.user == request.user
