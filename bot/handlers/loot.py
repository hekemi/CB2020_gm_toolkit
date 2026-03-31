"""Loot handler — кнопка 💰 Лут и /loot.

Flow
----
1. Пользователь нажимает «💰 Лут» или вводит /loot [level].
   → loot_button()  показывает инлайн-клавиатуру уровней богатства.
     Если /loot вызван с аргументом — генерирует немедленно.

2. Пользователь нажимает инлайн-кнопку уровня богатства.
   → loot_callback()  генерирует лут и показывает карточку.
"""

from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards import loot_wealth_keyboard, main_menu_keyboard
from gm_tools.loot import generate_loot

MAIN = 0
_WEALTH_LEVELS = ["poor", "street", "professional", "wealthy"]


async def loot_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Показывает инлайн-клавиатуру выбора уровня богатства."""
    if context.args:
        wealth = context.args[0].strip().lower()
        loot = generate_loot(wealth_level=wealth if wealth in _WEALTH_LEVELS else "street")
        await update.message.reply_text(
            loot.summary(), parse_mode="Markdown", reply_markup=main_menu_keyboard()
        )
        return MAIN

    await update.message.reply_text(
        "💰 *Генератор лута*\n\nВыбери уровень богатства противника/локации:",
        parse_mode="Markdown",
        reply_markup=loot_wealth_keyboard(),
    )
    return MAIN


async def loot_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обрабатывает нажатие инлайн-кнопки уровня богатства.

    Callback data: 'loot:<level>'
    """
    query = update.callback_query
    await query.answer()

    wealth = query.data.split(":", 1)[1]
    loot = generate_loot(wealth_level=wealth)
    await query.edit_message_text(loot.summary(), parse_mode="Markdown")
    await query.message.reply_text("Что дальше?", reply_markup=main_menu_keyboard())
    return MAIN
