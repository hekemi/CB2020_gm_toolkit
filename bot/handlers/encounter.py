"""Encounter handler — кнопка ⚠️ Энкаунтер и /encounter.

Flow
----
1. Пользователь нажимает «⚠️ Энкаунтер» или вводит /encounter [level].
   → encounter_button()  показывает инлайн-клавиатуру уровней опасности.
     Если /encounter вызван с аргументом — генерирует немедленно.

2. Пользователь нажимает инлайн-кнопку уровня.
   → encounter_callback()  генерирует энкаунтер и показывает карточку.
"""

from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards import encounter_level_keyboard, main_menu_keyboard
from gm_tools.encounter import DANGER_LEVELS, generate_encounter

MAIN = 0


async def encounter_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Показывает инлайн-клавиатуру выбора уровня опасности."""
    if context.args:
        level = context.args[0].strip().lower()
        enc = generate_encounter(danger_level=level if level in DANGER_LEVELS else None)
        await update.message.reply_text(
            enc.summary(), parse_mode="Markdown", reply_markup=main_menu_keyboard()
        )
        return MAIN

    await update.message.reply_text(
        "⚠️ *Генератор энкаунтеров*\n\nВыбери уровень опасности района:",
        parse_mode="Markdown",
        reply_markup=encounter_level_keyboard(),
    )
    return MAIN


async def encounter_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обрабатывает нажатие инлайн-кнопки уровня опасности.

    Callback data: 'enc:<level>'  или  'enc:random'
    """
    query = update.callback_query
    await query.answer()

    level_str = query.data.split(":", 1)[1]
    level = None if level_str == "random" else level_str

    enc = generate_encounter(danger_level=level)
    await query.edit_message_text(enc.summary(), parse_mode="Markdown")
    await query.message.reply_text("Что дальше?", reply_markup=main_menu_keyboard())
    return MAIN
