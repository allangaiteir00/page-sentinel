"""URLs da API REST do app monitors."""
from __future__ import annotations

from rest_framework.routers import DefaultRouter

from apps.monitors.views import MonitorChangeDiffView, MonitorViewSet

router = DefaultRouter()
router.register("monitors", MonitorViewSet, basename="monitor")
router.register("changes", MonitorChangeDiffView, basename="monitor-change")

urlpatterns = router.urls
