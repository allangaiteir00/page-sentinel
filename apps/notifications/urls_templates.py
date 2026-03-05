"""URLs template do app notifications."""
from django.urls import path

from apps.notifications.template_views import NotificationListView

urlpatterns = [
    path("", NotificationListView.as_view(), name="notification-list"),
]
