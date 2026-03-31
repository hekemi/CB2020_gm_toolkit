"""Tests for Django models: TgUser and Character.

Uses Django's TestCase which wraps every test in a transaction
that is rolled back after each test — no persistent test data.
"""

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cp20_project.settings")
os.environ.setdefault("DATABASE_NAME", ":memory:")
# Use an in-memory SQLite DB for tests
from django.test.utils import setup_test_environment
django.setup()

from django.test import TestCase

from gm_app.models import Character, TgUser


class TgUserModelTest(TestCase):
    def setUp(self):
        self.user = TgUser.objects.create(
            telegram_id=123456789,
            username="testuser",
            first_name="Test",
        )

    def test_str_with_username(self):
        self.assertEqual(str(self.user), "@testuser")

    def test_str_first_name_fallback(self):
        user = TgUser.objects.create(telegram_id=999, first_name="Alice")
        self.assertEqual(str(user), "Alice")

    def test_str_id_fallback(self):
        user = TgUser.objects.create(telegram_id=888)
        self.assertEqual(str(user), "888")

    def test_display_name(self):
        self.assertEqual(self.user.display_name, "@testuser")

    def test_get_or_create_idempotent(self):
        u1, created1 = TgUser.objects.get_or_create(telegram_id=123456789)
        u2, created2 = TgUser.objects.get_or_create(telegram_id=123456789)
        self.assertFalse(created1)
        self.assertFalse(created2)
        self.assertEqual(u1.pk, u2.pk)

    def test_unique_telegram_id(self):
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            TgUser.objects.create(telegram_id=123456789)


class CharacterModelTest(TestCase):
    def setUp(self):
        self.user = TgUser.objects.create(telegram_id=111, username="player1")
        self.char = Character.objects.create(
            tg_user=self.user,
            name="Viktor Volkov",
            role="Solo",
            rank="Veteran",
            stats={"INT": 7, "REF": 9, "TECH": 5, "COOL": 8,
                   "ATTR": 6, "LUCK": 7, "MA": 8, "BODY": 9, "EMP": 5},
        )

    def test_str(self):
        self.assertIn("Viktor Volkov", str(self.char))
        self.assertIn("Solo", str(self.char))

    def test_stats_display(self):
        display = self.char.stats_display()
        self.assertIn("INT:7", display)
        self.assertIn("REF:9", display)

    def test_ownership_via_related_manager(self):
        other_user = TgUser.objects.create(telegram_id=222)
        # other_user has no characters
        self.assertEqual(other_user.characters.count(), 0)
        # self.user has one character
        self.assertEqual(self.user.characters.count(), 1)

    def test_cascade_delete(self):
        """Deleting a TgUser should cascade-delete their characters."""
        char_pk = self.char.pk
        self.user.delete()
        self.assertFalse(Character.objects.filter(pk=char_pk).exists())

    def test_ownership_query(self):
        """Users cannot access characters that belong to others."""
        other_user = TgUser.objects.create(telegram_id=333)
        # Try to get self.char as other_user — should raise DoesNotExist
        with self.assertRaises(Character.DoesNotExist):
            other_user.characters.get(pk=self.char.pk)

    def test_json_stats_field(self):
        """Stats are stored and retrieved as a dict, not a string."""
        char = Character.objects.get(pk=self.char.pk)
        self.assertIsInstance(char.stats, dict)
        self.assertEqual(char.stats["REF"], 9)

    def test_notes_default_blank(self):
        self.assertEqual(self.char.notes, "")
