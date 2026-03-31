"""Django admin registrations for CP20-toolkit.

Registering TgUser and Character here gives the GM full CRUD access
at /admin/ using Django's built-in admin interface.
"""

from django.contrib import admin

from .models import Character, TgUser


@admin.register(TgUser)
class TgUserAdmin(admin.ModelAdmin):
    """Admin view for Telegram users."""

    list_display = ("telegram_id", "username", "first_name", "character_count", "created_at")
    search_fields = ("telegram_id", "username", "first_name")
    readonly_fields = ("telegram_id", "created_at")

    @admin.display(description="Characters")
    def character_count(self, obj):
        return obj.characters.count()


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    """Admin view for player characters."""

    list_display = ("name", "role", "rank", "tg_user", "created_at")
    list_filter = ("role", "rank")
    search_fields = ("name", "tg_user__username", "tg_user__first_name")
    readonly_fields = ("created_at", "updated_at")
