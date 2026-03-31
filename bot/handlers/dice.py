"""Dice handler — кнопка 🎲 Кубики и /roll.

Flow
----
1. Пользователь нажимает «🎲 Кубики» или вводит /roll.
   → dice_start()  показывает инлайн-клавиатуру быстрых бросков
     и переводит в состояние DICE_WAIT.

2a. Пользователь нажимает инлайн-кнопку (1d10, 2d6, …).
    → dice_quick_callback()  бросает кубики, показывает результат,
      возвращает в MAIN.

2b. Пользователь вводит произвольную нотацию текстом (2d6+3).
    → dice_roll()  бросает кубики, показывает результат,
      возвращает в MAIN.

Если /roll вызван сразу с аргументом (/roll 2d6+3) — бросает немедленно.
"""

from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards import dice_presets_keyboard, main_menu_keyboard
from gm_tools.dice_roller import roll

# Импортируем константы состояний из main, избегая циклических зависимостей.
# Значения совпадают: MAIN=0, DICE_WAIT=1, CHAR_NAME=2, CHAR_ROLE=3
MAIN      = 0
DICE_WAIT = 1


async def dice_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Показывает инлайн-клавиатуру быстрых бросков.

    Если команда /roll вызвана с аргументом (напр. /roll 2d6+3),
    бросаем немедленно и остаёмся в MAIN.
    Иначе переходим в состояние DICE_WAIT и ждём нотацию.
    """
    # /roll с аргументом — немедленный бросок
    if context.args:
        notation = context.args[0].strip()
        try:
            result = roll(notation)
            await update.message.reply_text(
                str(result),
                parse_mode="Markdown",
                reply_markup=main_menu_keyboard(),
            )
        except ValueError as exc:
            await update.message.reply_text(
                f"❌ {exc}",
                reply_markup=main_menu_keyboard(),
            )
        return MAIN

    # Кнопка меню или /roll без аргументов — показываем варианты
    await update.message.reply_text(
        "🎲 *Бросок кубиков*\n\nВыбери быстрый вариант или введи свою нотацию\n"
        "_(например: `2d6+3`, `1d10-2`, `3d10`)_",
        parse_mode="Markdown",
        reply_markup=dice_presets_keyboard(),
    )
    return DICE_WAIT


async def dice_quick_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обрабатывает нажатие инлайн-кнопки быстрого броска.

    Callback data: 'quickroll:<notation>'  или  'quickroll:custom'
    """
    query = update.callback_query
    await query.answer()  # убираем «часики» на кнопке

    data = query.data  # 'quickroll:1d10' / 'quickroll:custom'
    notation = data.split(":", 1)[1]

    if notation == "custom":
        # Просим ввести нотацию вручную — остаёмся в DICE_WAIT
        await query.edit_message_text(
            "✏️ Введи нотацию кубиков:\n_(например: `2d6+3`)_",
            parse_mode="Markdown",
        )
        return DICE_WAIT

    try:
        result = roll(notation)
        await query.edit_message_text(
            str(result),
            parse_mode="Markdown",
        )
    except ValueError as exc:
        await query.edit_message_text(f"❌ {exc}")

    # После показа результата возвращаемся в главное меню
    await query.message.reply_text(
        "Что дальше?",
        reply_markup=main_menu_keyboard(),
    )
    return MAIN


async def dice_roll(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Бросает кубики по нотации, введённой пользователем текстом.

    Вызывается из состояния DICE_WAIT когда пользователь напечатал
    произвольную строку вместо нажатия кнопки.
    """
    notation = update.message.text.strip()
    try:
        result = roll(notation)
        await update.message.reply_text(
            str(result),
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard(),
        )
    except ValueError as exc:
        await update.message.reply_text(
            f"❌ {exc}\n\nПопробуй ещё раз или нажми «❌ Отмена».",
        )
        # Остаёмся в DICE_WAIT, чтобы пользователь мог исправить ввод
        return DICE_WAIT

    return MAIN
