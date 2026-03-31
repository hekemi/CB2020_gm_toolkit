"""All Telegram keyboard definitions for the CP20 GM Toolkit bot.

Two kinds of keyboards are used:

ReplyKeyboardMarkup (замещает встроенную клавиатуру телефона)
    Кнопки видны всегда внизу экрана, как в примере из задания.
    Используются для главного меню и состояния «Отмена».

InlineKeyboardMarkup (кнопки под конкретным сообщением)
    Используются для подменю: выбор роли НПС, уровня опасности
    энкаунтера, уровня богатства лута, быстрых бросков кубиков.
    Нажатие отправляет CallbackQuery, а не обычное сообщение.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup

from gm_tools.encounter import DANGER_LEVELS
from gm_tools.npc_generator import ROLES

# ── Labels used in message filters ───────────────────────────────────────────
# Бот предназначен для игроков — только кубики, лут и персонажи.
BTN_DICE        = "🎲 Кубики"
BTN_LOOT        = "💰 Лут"
BTN_CHARACTERS  = "📋 Персонажи"
BTN_NEW_CHAR    = "➕ Новый персонаж"
BTN_CANCEL      = "❌ Отмена"
BTN_MAIN_MENU   = "🏠 Главное меню"


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Постоянная клавиатура главного меню (замещает стандартную клавиатуру).

    Отображается сразу под полем ввода и не исчезает между сообщениями.
    resize_keyboard=True — кнопки сжимаются по высоте, не занимая много места.

    Доступные функции для игрока:
        🎲 Кубики       — бросок кубиков
        💰 Лут          — генерация лута
        📋 Персонажи    — список своих персонажей
        ➕ Новый персонаж — создать персонажа
    """
    layout = [
        [BTN_DICE,       BTN_LOOT],
        [BTN_CHARACTERS, BTN_NEW_CHAR],
    ]
    return ReplyKeyboardMarkup(layout, resize_keyboard=True, is_persistent=True)


def cancel_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура с одной кнопкой «Отмена» — показывается во время диалогов."""
    return ReplyKeyboardMarkup([[BTN_CANCEL]], resize_keyboard=True)


# ── Inline keyboards ──────────────────────────────────────────────────────────

def npc_role_keyboard() -> InlineKeyboardMarkup:
    """Инлайн-клавиатура выбора роли НПС.

    Кнопки расположены по две в ряд для компактности.
    Callback data: 'npc:<role>'  или  'npc:random'
    """
    buttons = [InlineKeyboardButton(r, callback_data=f"npc:{r}") for r in ROLES]
    # Разбиваем на строки по 2 кнопки
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    # Кнопка «Случайно» в отдельной строке
    rows.append([InlineKeyboardButton("🎲 Случайно", callback_data="npc:random")])
    return InlineKeyboardMarkup(rows)


def encounter_level_keyboard() -> InlineKeyboardMarkup:
    """Инлайн-клавиатура выбора уровня опасности энкаунтера.

    Callback data: 'enc:<level>'  или  'enc:random'

    Иконки помогают быстро понять уровень угрозы без чтения текста.
    """
    icons = {"safe": "🟢", "moderate": "🟡", "dangerous": "🟠", "warzone": "🔴"}
    buttons = [
        InlineKeyboardButton(
            f"{icons.get(lvl, '')} {lvl.capitalize()}",
            callback_data=f"enc:{lvl}",
        )
        for lvl in DANGER_LEVELS
    ]
    rows = [[b] for b in buttons]  # каждый уровень в отдельной строке
    rows.append([InlineKeyboardButton("🎲 Случайно", callback_data="enc:random")])
    return InlineKeyboardMarkup(rows)


def loot_wealth_keyboard() -> InlineKeyboardMarkup:
    """Инлайн-клавиатура выбора уровня богатства для генерации лута.

    Callback data: 'loot:<level>'

    Иконки сопоставлены с уровнем достатка для интуитивного восприятия.
    """
    levels = [
        ("💸 Poor",         "poor"),
        ("🔫 Street",       "street"),
        ("🕵️ Professional", "professional"),
        ("💎 Wealthy",      "wealthy"),
    ]
    rows = [[InlineKeyboardButton(label, callback_data=f"loot:{key}")] for label, key in levels]
    return InlineKeyboardMarkup(rows)


def dice_presets_keyboard() -> InlineKeyboardMarkup:
    """Инлайн-клавиатура с быстрыми вариантами броска кубиков.

    Наиболее используемые в CP2020 нотации вынесены в кнопки.
    Кнопка «✏️ Своя нотация» предлагает ввести произвольное значение.
    Callback data: 'quickroll:<notation>'  или  'quickroll:custom'
    """
    presets = ["1d10", "2d6", "1d6", "3d6", "2d10", "1d10+3"]
    buttons = [InlineKeyboardButton(p, callback_data=f"quickroll:{p}") for p in presets]
    rows = [buttons[i:i + 3] for i in range(0, len(buttons), 3)]
    rows.append([InlineKeyboardButton("✏️ Своя нотация", callback_data="quickroll:custom")])
    return InlineKeyboardMarkup(rows)


def character_list_keyboard(characters) -> InlineKeyboardMarkup:
    """Инлайн-клавиатура со списком персонажей пользователя.

    Для каждого персонажа создаётся строка из двух кнопок:
        👁 Посмотреть  |  🗑 Удалить

    Callback data:
        'char_view:<id>'   — просмотр персонажа
        'char_del:<id>'    — запрос удаления
    """
    rows = []
    for char in characters:
        rows.append([
            InlineKeyboardButton(
                f"👁 {char.name} ({char.role})",
                callback_data=f"char_view:{char.pk}",
            ),
            InlineKeyboardButton(
                "🗑",
                callback_data=f"char_del:{char.pk}",
            ),
        ])
    return InlineKeyboardMarkup(rows)


def confirm_delete_keyboard(char_id: int) -> InlineKeyboardMarkup:
    """Инлайн-клавиатура подтверждения удаления персонажа.

    Callback data:
        'char_del_yes:<id>'  — подтвердить удаление
        'char_del_no'        — отменить
    """
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Да, удалить", callback_data=f"char_del_yes:{char_id}"),
        InlineKeyboardButton("❌ Отмена",      callback_data="char_del_no"),
    ]])


def role_select_keyboard() -> InlineKeyboardMarkup:
    """Инлайн-клавиатура выбора роли при создании нового персонажа.

    Callback data: 'charrole:<role>'
    """
    buttons = [InlineKeyboardButton(r, callback_data=f"charrole:{r}") for r in ROLES]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    return InlineKeyboardMarkup(rows)
