"""Character handler — персонажи игрока через кнопки и команды.

Авторизация
-----------
Каждый Telegram-пользователь видит только свои персонажи.
Владение проверяется через tg_user=<объект TgUser> в каждом запросе к БД.
Django ORM гарантирует, что пользователь никогда не получит данные другого игрока.

Flows
-----
📋 Персонажи / /characters
    → characters_button()  — список персонажей + инлайн-клавиатура
    → char_view_callback() — карточка одного персонажа
    → char_del_callback()  — запрос подтверждения удаления
    → char_del_yes_callback() / char_del_no_callback()

➕ Новый персонаж / /newcharacter
    MAIN  → newchar_start()    — просит ввести имя → CHAR_NAME
    CHAR_NAME → newchar_name_received() — сохраняет имя, показывает роли → CHAR_ROLE
    CHAR_ROLE → newchar_role_received() — создаёт персонажа → MAIN
"""

from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards import (
    cancel_keyboard,
    character_list_keyboard,
    confirm_delete_keyboard,
    main_menu_keyboard,
    role_select_keyboard,
)
from gm_app.models import Character, TgUser
from gm_tools.npc_generator import STATS, NPC_RANKS, _random_stat_value

MAIN      = 0
CHAR_NAME = 2
CHAR_ROLE = 3

# Ключ в context.user_data для временного хранения имени персонажа
# в процессе многошагового создания
_PENDING_NAME_KEY = "pending_char_name"


def _get_or_create_tg_user(update: Update) -> TgUser:
    """Возвращает TgUser для отправителя, создавая запись если она новая.

    Вызывается в начале каждого обработчика — так любой пользователь,
    написавший боту, автоматически появляется в базе данных.
    """
    tg = update.effective_user
    user, _ = TgUser.objects.get_or_create(
        telegram_id=tg.id,
        defaults={"username": tg.username, "first_name": tg.first_name},
    )
    return user


# ── 📋 Список персонажей ──────────────────────────────────────────────────────

async def characters_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Показывает список персонажей пользователя с инлайн-кнопками."""
    tg_user = _get_or_create_tg_user(update)
    characters = list(tg_user.characters.order_by("-created_at"))

    if not characters:
        await update.message.reply_text(
            "У тебя пока нет персонажей.\n"
            f"Нажми *{chr(10133)} Новый персонаж* чтобы создать первого!",
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard(),
        )
        return MAIN

    await update.message.reply_text(
        f"📋 *Твои персонажи* ({len(characters)}):\n\n"
        "👁 — посмотреть  |  🗑 — удалить",
        parse_mode="Markdown",
        reply_markup=character_list_keyboard(characters),
    )
    return MAIN


async def char_view_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Показывает подробную карточку одного персонажа.

    Callback data: 'char_view:<id>'
    """
    query = update.callback_query
    await query.answer()

    char_id = int(query.data.split(":")[1])
    tg_user = _get_or_create_tg_user(update)

    try:
        # tg_user= — проверка владения: пользователь получает только свой персонаж
        char = tg_user.characters.get(pk=char_id)
    except Character.DoesNotExist:
        await query.answer("Персонаж не найден или не принадлежит тебе.", show_alert=True)
        return MAIN

    await query.message.reply_text(
        f"🔫 *{char.name}* (#{char.pk})\n"
        f"Роль: {char.role}  |  Ранг: {char.rank}\n\n"
        f"📊 {char.stats_display()}"
        + (f"\n\n📝 {char.notes}" if char.notes else ""),
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )
    return MAIN


async def char_del_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Запрашивает подтверждение перед удалением.

    Callback data: 'char_del:<id>'
    """
    query = update.callback_query
    await query.answer()

    char_id = int(query.data.split(":")[1])
    tg_user = _get_or_create_tg_user(update)

    try:
        char = tg_user.characters.get(pk=char_id)
    except Character.DoesNotExist:
        await query.answer("Персонаж не найден.", show_alert=True)
        return MAIN

    await query.message.reply_text(
        f"⚠️ Удалить персонажа *{char.name}*?\nЭто действие необратимо.",
        parse_mode="Markdown",
        reply_markup=confirm_delete_keyboard(char_id),
    )
    return MAIN


async def char_del_yes_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Удаляет персонажа после подтверждения.

    Callback data: 'char_del_yes:<id>'
    """
    query = update.callback_query
    await query.answer()

    char_id = int(query.data.split(":")[1])
    tg_user = _get_or_create_tg_user(update)

    deleted, _ = tg_user.characters.filter(pk=char_id).delete()
    if deleted:
        await query.edit_message_text("🗑 Персонаж удалён.")
    else:
        await query.edit_message_text("❌ Персонаж не найден.")

    await query.message.reply_text("Что дальше?", reply_markup=main_menu_keyboard())
    return MAIN


async def char_del_no_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Отменяет удаление персонажа.

    Callback data: 'char_del_no'
    """
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("Удаление отменено.")
    await query.message.reply_text("Что дальше?", reply_markup=main_menu_keyboard())
    return MAIN


# ── ➕ Создание нового персонажа ──────────────────────────────────────────────

async def newchar_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начинает диалог создания персонажа — просит ввести имя.

    Переходит в состояние CHAR_NAME.
    """
    await update.message.reply_text(
        "➕ *Новый персонаж*\n\nВведи имя персонажа:",
        parse_mode="Markdown",
        reply_markup=cancel_keyboard(),   # показываем кнопку «Отмена»
    )
    return CHAR_NAME


async def newchar_name_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Получает имя персонажа и предлагает выбрать роль.

    Переходит в состояние CHAR_ROLE.
    """
    name = update.message.text.strip()

    if len(name) > 64:
        await update.message.reply_text(
            "❌ Имя слишком длинное (макс. 64 символа). Попробуй ещё раз:"
        )
        return CHAR_NAME  # остаёмся, ждём нового ввода

    # Сохраняем имя в контексте пользователя для следующего шага
    context.user_data[_PENDING_NAME_KEY] = name

    await update.message.reply_text(
        f"Имя: *{name}*\n\nТеперь выбери роль персонажа:",
        parse_mode="Markdown",
        reply_markup=role_select_keyboard(),
    )
    return CHAR_ROLE


async def newchar_role_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Создаёт персонажа после выбора роли через инлайн-кнопку.

    Callback data: 'charrole:<role>'
    Переходит в MAIN и восстанавливает главное меню.
    """
    query = update.callback_query
    await query.answer()

    role = query.data.split(":", 1)[1]
    name = context.user_data.pop(_PENDING_NAME_KEY, "Безымянный")

    tg_user = _get_or_create_tg_user(update)

    # Генерируем статы как у «Street punk» — хорошая стартовая точка
    rank = "Street punk"
    stats = {stat: _random_stat_value(rank) for stat in STATS}

    char = Character.objects.create(
        tg_user=tg_user,
        name=name,
        role=role,
        rank=rank,
        stats=stats,
    )

    await query.edit_message_text(
        f"✅ *{char.name}* создан! (#{char.pk})\n\n"
        f"Роль: {char.role}  |  Ранг: {char.rank}\n"
        f"📊 {char.stats_display()}",
        parse_mode="Markdown",
    )
    await query.message.reply_text(
        "Персонаж сохранён. Что дальше?",
        reply_markup=main_menu_keyboard(),
    )
    return MAIN
