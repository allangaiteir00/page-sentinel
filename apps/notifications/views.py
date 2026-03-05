"""Views API do app notifications."""
from __future__ import annotations

from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from apps.notifications.models import Notification
from apps.notifications.serializers import NotificationSerializer
from apps.notifications.services import mark_all_read, mark_notification_read


@extend_schema(tags=["Notifications"])
class NotificationViewSet(viewsets.GenericViewSet):
    """ViewSet de notificações do usuário autenticado."""

    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).select_related("monitor")

    @extend_schema(summary="Listar notificações", responses={200: NotificationSerializer(many=True)})
    def list(self, request: Request) -> Response:
        """Retorna todas as notificações do usuário, não lidas primeiro."""
        qs = self.get_queryset().order_by("is_read", "-created_at")
        return Response(NotificationSerializer(qs, many=True).data)

    @extend_schema(summary="Marcar notificação como lida", responses={200: NotificationSerializer})
    @action(detail=True, methods=["post"], url_path="read")
    def read(self, request: Request, pk: str = None) -> Response:
        """Marca uma notificação específica como lida."""
        try:
            notification = mark_notification_read(notification_id=pk, user=request.user)
        except Notification.DoesNotExist:
            raise NotFound("Notificação não encontrada.")
        return Response(NotificationSerializer(notification).data)

    @extend_schema(summary="Marcar todas como lidas", responses={200: {"type": "object", "properties": {"marked": {"type": "integer"}}}})
    @action(detail=False, methods=["post"], url_path="read-all")
    def read_all(self, request: Request) -> Response:
        """Marca todas as notificações do usuário como lidas."""
        marked = mark_all_read(user=request.user)
        return Response({"marked": marked})
