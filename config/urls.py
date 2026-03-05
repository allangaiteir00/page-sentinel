"""URLs centrais do Page Sentinel."""
from __future__ import annotations

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    # Admin
    path("admin/", admin.site.urls),

    # Auth (login / logout / password)
    path("accounts/login/", auth_views.LoginView.as_view(template_name="auth/login.html"), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),

    # Templates — Monitors
    path("", include("apps.monitors.urls_templates")),

    # Templates — Notifications
    path("notifications/", include("apps.notifications.urls_templates")),

    # API v1
    path("api/v1/", include("apps.monitors.urls")),
    path("api/v1/", include("apps.notifications.urls")),

    # OpenAPI Schema + Swagger UI
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/v1/schema/swagger/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]
