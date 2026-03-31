"""Django ORM models for CP20-toolkit.

TgUser    — a Telegram user who has interacted with the bot
Character — a player character belonging to a TgUser

Authentication for the GM web interface uses Django's built-in User model
(django.contrib.auth.models.User).  Create a GM account with:
    python manage.py createsuperuser
"""

from django.db import models


class TgUser(models.Model):
    """A Telegram user registered automatically on first bot interaction.

    Fields
    ------
    telegram_id : BigIntegerField (unique)
        Telegram's own numeric user id — stable even when the user
        changes their @handle or display name.
    username : CharField (nullable)
        Telegram @handle.  May be None if the user has not set one.
    first_name : CharField (nullable)
        Display name from Telegram.
    created_at : DateTimeField (auto)
        Timestamp of first interaction with the bot.
    """

    telegram_id = models.BigIntegerField(unique=True)
    username = models.CharField(max_length=64, null=True, blank=True)
    first_name = models.CharField(max_length=64, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Telegram User"
        verbose_name_plural = "Telegram Users"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        if self.username:
            return f"@{self.username}"
        if self.first_name:
            return self.first_name
        return str(self.telegram_id)

    @property
    def display_name(self) -> str:
        """Human-readable label for templates."""
        return str(self)


class Character(models.Model):
    """A Cyberpunk 2020 player character owned by a Telegram user.

    Fields
    ------
    tg_user : ForeignKey → TgUser
        The owning player.  Deleting a TgUser cascades to their characters.
    name : CharField
        Character name chosen by the player (max 64 chars).
    role : CharField
        CP2020 role string, e.g. "Solo".
    rank : CharField
        Experience tier, e.g. "Street punk".
    stats : JSONField
        Dict mapping stat names (INT, REF, etc.) to integer values.
        Stored natively in SQLite as JSON text by Django's JSONField.
    notes : TextField
        Optional free-text notes set by the player.
    created_at / updated_at : DateTimeField (auto)
    """

    tg_user = models.ForeignKey(
        TgUser,
        on_delete=models.CASCADE,
        related_name="characters",
    )
    name = models.CharField(max_length=64)
    role = models.CharField(max_length=32)
    rank = models.CharField(max_length=32, default="Street punk")
    # JSONField stores the {stat: value} dict natively — no manual json.dumps needed
    stats = models.JSONField(default=dict)
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Character"
        verbose_name_plural = "Characters"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} ({self.role}) — {self.tg_user}"

    def stats_display(self) -> str:
        """Compact one-line stats string, e.g. 'INT:7  REF:9 …'."""
        return "  ".join(f"{k}:{v}" for k, v in self.stats.items())
