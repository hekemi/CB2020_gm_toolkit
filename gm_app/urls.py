"""URL patterns for the GM web interface."""

from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "gm_app"

urlpatterns = [
    # Root → dashboard redirect
    path("", views.index, name="index"),
    # GM dashboard
    path("gm/", views.dashboard, name="dashboard"),
    path("gm/players/", views.players, name="players"),
    path("gm/players/<int:telegram_id>/", views.player_detail, name="player_detail"),
    path("gm/tools/", views.tools, name="tools"),
    # Auth — use Django's built-in views with custom templates
    path(
        "gm/login/",
        auth_views.LoginView.as_view(template_name="gm_app/login.html"),
        name="login",
    ),
    path(
        "gm/logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),
]
