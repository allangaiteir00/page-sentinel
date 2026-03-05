"""URLs de template do app monitors."""
from __future__ import annotations

from django.urls import path

from apps.monitors.template_views import (
    MonitorCheckView,
    MonitorCreateView,
    MonitorDeleteView,
    MonitorDetailView,
    MonitorDiffView,
    MonitorListView,
    MonitorResetView,
    MonitorSnapshotView,
)

urlpatterns = [
    path("", MonitorListView.as_view(), name="monitor-list-view"),
    path("monitors/create/", MonitorCreateView.as_view(), name="monitor-create"),
    path("monitors/<uuid:pk>/", MonitorDetailView.as_view(), name="monitor-detail-view"),
    path("monitors/<uuid:pk>/delete/", MonitorDeleteView.as_view(), name="monitor-delete"),
    path("monitors/<uuid:pk>/check/", MonitorCheckView.as_view(), name="monitor-check"),
    path("monitors/<uuid:pk>/reset/", MonitorResetView.as_view(), name="monitor-reset"),
    path("monitors/<uuid:pk>/snapshot/", MonitorSnapshotView.as_view(), name="monitor-snapshot"),
    path("monitors/<uuid:pk>/diff/<uuid:change_id>/", MonitorDiffView.as_view(), name="monitor-diff"),
]
