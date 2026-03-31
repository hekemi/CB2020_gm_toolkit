"""Django management command: python manage.py runbot

Starts the Telegram bot inside the Django process so that the bot
has direct access to Django models without any extra setup.

Usage:
    python manage.py runbot
"""

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Start the CP20 Telegram bot"

    def handle(self, *args, **options):
        # Import here (Django is already set up by manage.py)
        from bot.main import main
        self.stdout.write(self.style.SUCCESS("Starting CP20 Telegram bot..."))
        main()
