"""URL configuration for CP20-toolkit."""

from django.contrib import admin
from django.shortcuts import redirect
from django.urls import include, path


def root_redirect(request):
    return redirect("/gm/")


urlpatterns = [
    # Django built-in admin — full data management at /admin/
    path("admin/", admin.site.urls),
    # Custom GM dashboard at /gm/
    path("", include("gm_app.urls")),
]
