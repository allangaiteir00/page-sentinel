"""Views API (DRF) do app monitors."""
from __future__ import annotations

from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from apps.monitors.exceptions import (
    InvalidIntervalException,
    MonitorNotFoundException,
    ScraperException,
)
from apps.monitors.models import Monitor, MonitorChange
from apps.monitors.permissions import IsMonitorOwner
from apps.monitors.selectors import get_change, get_monitor, list_changes, list_monitors
from apps.monitors.serializers import (
    MonitorChangeDiffSerializer,
    MonitorChangeSerializer,
    MonitorCreateSerializer,
    MonitorSerializer,
)
from apps.monitors.services import (
    create_monitor,
    delete_monitor,
    reset_monitor_status,
    run_check,
)


@extend_schema(tags=["Monitors"])
@extend_schema_view(
    list=extend_schema(summary="Listar monitors do usuário autenticado"),
    create=extend_schema(summary="Criar novo monitor"),
    retrieve=extend_schema(summary="Detalhar um monitor"),
    destroy=extend_schema(summary="Deletar um monitor"),
)
class MonitorViewSet(viewsets.GenericViewSet):
    """ViewSet para gerenciamento de monitors de sites."""

    permission_classes = [IsAuthenticated, IsMonitorOwner]
    serializer_class = MonitorSerializer

    def get_queryset(self):
        return list_monitors(user=self.request.user)

    def get_object(self):
        try:
            monitor = get_monitor(
                monitor_id=self.kwargs["pk"],
                user=self.request.user,
            )
            self.check_object_permissions(self.request, monitor)
            return monitor
        except Monitor.DoesNotExist:
            raise NotFound("Monitor não encontrado.")

    @extend_schema(summary="Listar monitors", responses={200: MonitorSerializer(many=True)})
    def list(self, request: Request) -> Response:
        """Retorna todos os monitors do usuário autenticado."""
        qs = self.get_queryset()
        serializer = MonitorSerializer(qs, many=True)
        return Response(serializer.data)

    @extend_schema(
        summary="Criar monitor",
        request=MonitorCreateSerializer,
        responses={201: MonitorSerializer},
    )
    def create(self, request: Request) -> Response:
        """Cria um novo monitor para o usuário autenticado."""
        serializer = MonitorCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            monitor = create_monitor(
                url=serializer.validated_data["url"],
                interval_seconds=serializer.validated_data["interval_seconds"],
                name=serializer.validated_data.get("name", ""),
                user=request.user,
            )
        except InvalidIntervalException as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(MonitorSerializer(monitor).data, status=status.HTTP_201_CREATED)

    @extend_schema(summary="Detalhar monitor", responses={200: MonitorSerializer})
    def retrieve(self, request: Request, pk: str = None) -> Response:
        """Retorna os detalhes de um monitor específico."""
        monitor = self.get_object()
        return Response(MonitorSerializer(monitor).data)

    @extend_schema(summary="Deletar monitor", responses={204: None})
    def destroy(self, request: Request, pk: str = None) -> Response:
        """Deleta permanentemente um monitor e seu histórico."""
        try:
            delete_monitor(monitor_id=pk, user=request.user)
        except MonitorNotFoundException:
            raise NotFound("Monitor não encontrado.")
        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(
        summary="Verificar manualmente",
        request=None,
        responses={
            200: OpenApiResponse(description="Sem mudanças detectadas"),
            201: MonitorChangeSerializer,
        },
    )
    @action(detail=True, methods=["post"], url_path="check")
    def check(self, request: Request, pk: str = None) -> Response:
        """Executa uma verificação manual imediata do monitor."""
        monitor = self.get_object()

        try:
            change = run_check(monitor_id=str(monitor.id))
        except Exception as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        if change:
            return Response(MonitorChangeSerializer(change).data, status=status.HTTP_201_CREATED)

        return Response({"detail": "Sem mudanças detectadas."}, status=status.HTTP_200_OK)

    @extend_schema(
        summary="Resetar status de mudança",
        request=None,
        responses={200: MonitorSerializer},
    )
    @action(detail=True, methods=["post"], url_path="reset")
    def reset(self, request: Request, pk: str = None) -> Response:
        """Reseta o status has_change do monitor, voltando para ACTIVE."""
        try:
            monitor = reset_monitor_status(monitor_id=pk, user=request.user)
        except MonitorNotFoundException:
            raise NotFound("Monitor não encontrado.")
        return Response(MonitorSerializer(monitor).data)

    @extend_schema(
        summary="Histórico de mudanças do monitor",
        responses={200: MonitorChangeSerializer(many=True)},
    )
    @action(detail=True, methods=["get"], url_path="changes")
    def changes(self, request: Request, pk: str = None) -> Response:
        """Retorna o histórico de todas as mudanças detectadas no monitor."""
        monitor = self.get_object()
        qs = list_changes(monitor=monitor)
        serializer = MonitorChangeSerializer(qs, many=True)
        return Response(serializer.data)


@extend_schema(tags=["Changes"])
class MonitorChangeDiffView(viewsets.GenericViewSet):
    """ViewSet para acesso ao diff detalhado de uma mudança."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Ver diff detalhado de uma mudança",
        responses={200: MonitorChangeDiffSerializer},
    )
    def retrieve(self, request: Request, pk: str = None) -> Response:
        """Retorna o diff completo (old_html, new_html, diff_content) de uma mudança."""
        try:
            change = get_change(change_id=pk, user=request.user)
        except MonitorChange.DoesNotExist:
            raise NotFound("Mudança não encontrada.")

        return Response(MonitorChangeDiffSerializer(change).data)
