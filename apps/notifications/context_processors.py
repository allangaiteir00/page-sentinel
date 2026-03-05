"""Context processor para contagem de notificações não lidas."""
from __future__ import annotations

from django.http import HttpRequest


def unread_notifications_count(request: HttpRequest) -> dict:
    """Injeta a contagem de notificações não lidas em todos os templates."""
    if not request.user.is_authenticated:
        return {"unread_notifications_count": 0}

    count = request.user.notifications.filter(is_read=False).count()
    return {"unread_notifications_count": count}
