"""Main entry point for the CP20 GM Toolkit Telegram bot.

Architecture
------------
The entire bot is driven by a single ConversationHandler so that each
user's interaction state (which step of a multi-step flow they are in)
is tracked independently and correctly.

States
------
MAIN         — default state; main Reply Keyboard visible at bottom of screen
DICE_WAIT    — waiting for the user to type (or tap) a dice notation
CHAR_NAME    — waiting for the new character's name
CHAR_ROLE    — waiting for the new character's role (via inline keyboard)

Django ORM
----------
The bot uses Django models (TgUser, Character) directly.  Django is
initialised once at startup via django.setup() before any model is imported.
Both the bot and the web interface share the same SQLite database.

Run
---
    python manage.py runbot          # preferred (management command)
    python -m bot.main               # also works
"""

import logging
import os
import django

# ── Django bootstrap ─────────────────────────────────────────────────────────
# Must happen BEFORE any gm_app model is imported.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cp20_project.settings")
django.setup()

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    filters,
)

# Import handlers after django.setup()
from bot.handlers.characters import (
    char_del_callback,
    char_del_no_callback,
    char_del_yes_callback,
    char_view_callback,
    characters_button,
    newchar_name_received,
    newchar_role_received,
    newchar_start,
)
from bot.handlers.dice import dice_quick_callback, dice_roll, dice_start
from bot.handlers.loot import loot_button, loot_callback
from bot.keyboards import (
    BTN_CANCEL,
    BTN_CHARACTERS,
    BTN_DICE,
    BTN_LOOT,
    BTN_MAIN_MENU,
    BTN_NEW_CHAR,
    main_menu_keyboard,
)

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ── Conversation states ───────────────────────────────────────────────────────
MAIN, DICE_WAIT, CHAR_NAME, CHAR_ROLE = range(4)

HELP_TEXT = (
    "🤖 *CP20 GM Toolkit — Игрок*\n\n"
    "Используй кнопки меню внизу экрана:\n\n"
    f"*{BTN_DICE}* — бросок кубиков\n"
    f"*{BTN_LOOT}* — случайный лут\n"
    f"*{BTN_CHARACTERS}* — список твоих персонажей\n"
    f"*{BTN_NEW_CHAR}* — создать нового персонажа\n\n"
    "Команды:\n"
    "/roll 2d6+3 — прямой бросок кубиков\n"
    "/help       — эта справка"
)


# ── /start and /help ──────────────────────────────────────────────────────────

async def start(update: Update, context) -> int:
    """Send welcome message and show the main Reply Keyboard.

    Returns MAIN state so the ConversationHandler starts tracking the user.
    """
    await update.message.reply_text(
        "🔫 *Добро пожаловать в CP20 GM Toolkit!*\n\n"
        "Выбирай действие кнопками внизу экрана 👇",
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )
    return MAIN


async def help_cmd(update: Update, context) -> int:
    """Show help text and restore the main keyboard."""
    await update.message.reply_text(
        HELP_TEXT,
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )
    return MAIN


async def cancel(update: Update, context) -> int:
    """Cancel the current sub-flow and return to the main menu."""
    await update.message.reply_text(
        "Отменено. Возвращаемся в главное меню.",
        reply_markup=main_menu_keyboard(),
    )
    return MAIN


async def unknown_message(update: Update, context) -> int:
    """Remind the user to use the menu buttons for unrecognised text."""
    await update.message.reply_text(
        "Используй кнопки меню внизу 👇",
        reply_markup=main_menu_keyboard(),
    )
    return MAIN


# ── BUILD THE APPLICATION ─────────────────────────────────────────────────────

def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN не задан. "
            "Скопируй .env.example → .env и вставь токен."
        )

    app = Application.builder().token(token).build()

    # ------------------------------------------------------------------
    # ConversationHandler — единый обработчик всего взаимодействия с ботом.
    #
    # MAIN state: все кнопки главного меню и команды
    # DICE_WAIT:  ожидание нотации кубиков (текст или quickroll callback)
    # CHAR_NAME:  ожидание имени нового персонажа
    # CHAR_ROLE:  ожидание выбора роли (inline keyboard callback)
    # ------------------------------------------------------------------
    conv = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            CommandHandler("help", help_cmd),
        ],
        states={
            MAIN: [
                # ── Reply Keyboard buttons ──────────────────────────────
                MessageHandler(filters.Regex(f"^{re_esc(BTN_DICE)}$"),       dice_start),
                MessageHandler(filters.Regex(f"^{re_esc(BTN_LOOT)}$"),       loot_button),
                MessageHandler(filters.Regex(f"^{re_esc(BTN_CHARACTERS)}$"), characters_button),
                MessageHandler(filters.Regex(f"^{re_esc(BTN_NEW_CHAR)}$"),   newchar_start),
                MessageHandler(filters.Regex(f"^{re_esc(BTN_MAIN_MENU)}$"), cancel),
                # ── Slash commands (backward compat) ────────────────────
                CommandHandler("roll",         dice_start),
                CommandHandler("loot",         loot_button),
                CommandHandler("characters",   characters_button),
                CommandHandler("newcharacter", newchar_start),
                CommandHandler("help",         help_cmd),
                # ── Inline keyboard callbacks (single-step results) ─────
                CallbackQueryHandler(loot_callback,         pattern=r"^loot:"),
                CallbackQueryHandler(char_view_callback,    pattern=r"^char_view:"),
                CallbackQueryHandler(char_del_callback,     pattern=r"^char_del:\d+$"),
                CallbackQueryHandler(char_del_yes_callback, pattern=r"^char_del_yes:"),
                CallbackQueryHandler(char_del_no_callback,  pattern=r"^char_del_no$"),
                # ── Catch-all for unrecognised text ─────────────────────
                MessageHandler(filters.TEXT & ~filters.COMMAND, unknown_message),
            ],
            DICE_WAIT: [
                # Quick-roll button tapped (inline keyboard)
                CallbackQueryHandler(dice_quick_callback, pattern=r"^quickroll:"),
                # User typed a notation manually
                MessageHandler(filters.TEXT & ~filters.COMMAND, dice_roll),
                MessageHandler(filters.Regex(f"^{re_esc(BTN_CANCEL)}$"), cancel),
            ],
            CHAR_NAME: [
                # User typed the character name
                MessageHandler(filters.TEXT & ~filters.COMMAND, newchar_name_received),
                MessageHandler(filters.Regex(f"^{re_esc(BTN_CANCEL)}$"), cancel),
            ],
            CHAR_ROLE: [
                # User tapped a role button (inline keyboard)
                CallbackQueryHandler(newchar_role_received, pattern=r"^charrole:"),
                MessageHandler(filters.Regex(f"^{re_esc(BTN_CANCEL)}$"), cancel),
            ],
        },
        fallbacks=[
            CommandHandler("start", start),
            MessageHandler(filters.Regex(f"^{re_esc(BTN_CANCEL)}$"), cancel),
            MessageHandler(filters.Regex(f"^{re_esc(BTN_MAIN_MENU)}$"), cancel),
        ],
        per_chat=True,   # state tracked per chat (one state per user)
        allow_reentry=True,
    )

    app.add_handler(conv)

    logger.info("Бот запущен. Ctrl+C для остановки.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


def re_esc(text: str) -> str:
    """Escape special regex characters in button label strings."""
    import re
    return re.escape(text)


if __name__ == "__main__":
    main()
