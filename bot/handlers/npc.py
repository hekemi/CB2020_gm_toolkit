"""NPC handler — кнопка 👤 НПС и /npc.

Flow
----
1. Пользователь нажимает «👤 НПС» или вводит /npc [role].
   → npc_button()  показывает инлайн-клавиатуру с ролями.
     Если /npc вызван с аргументом-ролью — генерирует немедленно.

2. Пользователь нажимает инлайн-кнопку роли.
   → npc_callback()  генерирует НПС, показывает карточку,
     остаётся в MAIN.
"""

from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards import main_menu_keyboard, npc_role_keyboard
from gm_tools.npc_generator import ROLES, generate_npc

MAIN = 0


async def npc_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Показывает инлайн-клавиатуру выбора роли НПС.

    Если вызван как /npc Solo — генерирует НПС с указанной ролью сразу.
    """
    # /npc с конкретной ролью
    if context.args:
        role_str = " ".join(context.args).strip().title()
        if role_str not in ROLES:
            roles_list = ", ".join(ROLES)
            await update.message.reply_text(
                f"❌ Неизвестная роль «{role_str}».\nДоступные: {roles_list}",
                reply_markup=main_menu_keyboard(),
            )
            return MAIN
        npc = generate_npc(role=role_str)
        await update.message.reply_text(
            npc.summary(), parse_mode="Markdown", reply_markup=main_menu_keyboard()
        )
        return MAIN

    await update.message.reply_text(
        "👤 *Генератор НПС*\n\nВыбери роль или нажми «Случайно»:",
        parse_mode="Markdown",
        reply_markup=npc_role_keyboard(),
    )
    return MAIN


async def npc_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обрабатывает нажатие инлайн-кнопки роли.

    Callback data: 'npc:<role>'  или  'npc:random'
    """
    query = update.callback_query
    await query.answer()

    role_str = query.data.split(":", 1)[1]
    role = None if role_str == "random" else role_str

    npc = generate_npc(role=role)
    # Заменяем сообщение с клавиатурой на карточку НПС
    await query.edit_message_text(npc.summary(), parse_mode="Markdown")
    # Восстанавливаем главное меню
    await query.message.reply_text("Что дальше?", reply_markup=main_menu_keyboard())
    return MAIN
