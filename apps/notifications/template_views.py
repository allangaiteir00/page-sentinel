"""Template views do app notifications."""
from __future__ import annotations

from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView

from apps.notifications.models import Notification
from apps.notifications.services import mark_all_read


class NotificationListView(LoginRequiredMixin, ListView):
    """Lista notificações do usuário e oferece ação de marcar todas como lidas."""

    template_name = "notifications/list.html"
    context_object_name = "notifications"
    paginate_by = 30

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).select_related("monitor")

    def post(self, request):
        """Marca todas as notificações como lidas."""
        from django.contrib import messages
        from django.shortcuts import redirect
        mark_all_read(user=request.user)
        messages.success(request, "Todas as notificações foram marcadas como lidas.")
        return redirect("notification-list")
