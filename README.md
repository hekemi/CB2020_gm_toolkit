# CP20-toolkit

Набор инструментов для гейм-мастера настольной ролевой игры **Cyberpunk 2020**.

- **Telegram-бот** с удобными кнопками для игроков и ГМ
- **Веб-интерфейс** для гейм-мастера с авторизацией (Django)
- **База данных** (SQLite через Django ORM) — каждый игрок видит только своих персонажей

---

## Содержание

- [Возможности](#возможности)
- [Структура проекта](#структура-проекта)
- [Требования](#требования)
- [Установка](#установка)
- [Настройка](#настройка)
- [Запуск бота](#запуск-бота)
- [Запуск веб-интерфейса ГМ](#запуск-веб-интерфейса-гм)
- [Telegram-бот — кнопки и команды](#telegram-бот--кнопки-и-команды)
- [Веб-интерфейс ГМ](#веб-интерфейс-гм)
- [GM-инструменты (Python API)](#gm-инструменты-python-api)
- [Тесты](#тесты)

---

## Возможности

| Компонент | Описание |
|---|---|
| 🎲 **Кубики** | Нотация NdX+Y, быстрые кнопки, произвольный ввод |
| 👤 **НПС** | Случайный NPC с ролью, статами, снаряжением, характером |
| ⚠️ **Энкаунтеры** | Случайные уличные события по уровню опасности района |
| 💰 **Лут** | Случайное снаряжение и евродоллары по уровню богатства |
| 📋 **Персонажи** | Создание, просмотр, удаление — каждый видит только свои |
| 🔒 **Авторизация** | Бот: по Telegram ID; веб: Django Login (superuser) |
| 🌐 **Веб-интерфейс** | Дашборд ГМ, список игроков, инструменты, тёмная тема |

---

## Структура проекта

```
CP20-toolkit/
│
├── manage.py                        # Django CLI (миграции, runserver, runbot)
│
├── cp20_project/                    # Настройки Django-проекта
│   ├── settings.py                  # Конфигурация (SECRET_KEY, DB, и т.д.)
│   └── urls.py                      # Главный роутер URL
│
├── gm_app/                          # Django-приложение
│   ├── models.py                    # TgUser, Character (Django ORM → SQLite)
│   ├── admin.py                     # Регистрация моделей в /admin/
│   ├── views.py                     # Вью ГМ-панели
│   ├── urls.py                      # URL-паттерны /gm/
│   ├── templates/gm_app/            # Шаблоны (тёмная киберпанк-тема)
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── players.html
│   │   ├── player_detail.html
│   │   └── tools.html
│   └── management/commands/
│       └── runbot.py                # python manage.py runbot
│
├── bot/                             # Telegram-бот
│   ├── main.py                      # ConversationHandler + запуск бота
│   ├── keyboards.py                 # Все клавиатуры (Reply + Inline)
│   └── handlers/
│       ├── dice.py                  # 🎲 Кубики
│       ├── npc.py                   # 👤 НПС
│       ├── encounter.py             # ⚠️ Энкаунтер
│       ├── loot.py                  # 💰 Лут
│       └── characters.py           # 📋 Персонажи + ➕ Новый персонаж
│
├── gm_tools/                        # Логика генерации (без зависимостей от Telegram/Django)
│   ├── dice_roller.py
│   ├── npc_generator.py
│   ├── encounter.py
│   └── loot.py
│
├── tests/                           # Тесты
│   ├── test_dice_roller.py
│   ├── test_npc_generator.py
│   ├── test_encounter.py
│   └── test_models.py               # Django ORM тесты
│
├── .env.example                     # Шаблон переменных окружения
├── requirements.txt
└── README.md
```

---

## Требования

- Python **3.12+**
- Telegram-аккаунт и бот от [@BotFather](https://t.me/BotFather)

---

## Установка

```bash
# 1. Клонировать репозиторий
git clone https://github.com/hekemi/CP20-toolkit.git
cd CP20-toolkit

# 2. Создать виртуальное окружение
python3 -m venv .venv
source .venv/bin/activate       # Linux / macOS
# .venv\Scripts\activate        # Windows

# 3. Установить зависимости
pip install -r requirements.txt
```

---

## Настройка

```bash
cp .env.example .env
```

Открой `.env` и заполни:

```dotenv
# Токен бота от @BotFather
TELEGRAM_BOT_TOKEN=1234567890:ABCDEFabcdef...

# Секретный ключ Django (сгенерируй случайный):
# python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
DJANGO_SECRET_KEY=your-random-secret-key

# Имя файла SQLite (хранится в корне проекта)
DATABASE_NAME=cp20_toolkit.db
```

Применить миграции и создать аккаунт ГМ:

```bash
python manage.py migrate
python manage.py createsuperuser   # придумай логин и пароль для входа в веб-панель
```

---

## Запуск бота

```bash
python manage.py runbot
```

Или напрямую:

```bash
python -m bot.main
```

Найди бота в Telegram → нажми **Start** → увидишь клавиатуру с кнопками внизу экрана.

---

## Запуск веб-интерфейса ГМ

```bash
python manage.py runserver
```

Открой в браузере: **http://127.0.0.1:8000/gm/**

Войди с логином и паролем, которые задал через `createsuperuser`.

> Бот и веб-интерфейс можно запускать одновременно в разных терминалах —
> они работают с одной базой данных независимо друг от друга.

---

## Telegram-бот — кнопки и команды

После `/start` внизу экрана появляется постоянная **клавиатура** (заменяет стандартную):

```
┌──────────────┬──────────────┐
│  🎲 Кубики                  │
├──────────────┼──────────────┤
│   👤 НПС    │   💰 Лут     │
├──────────────┼──────────────┤
│📋 Персонажи │➕ Новый перс.│
└──────────────┴──────────────┘
```

### 🎲 Кубики

Нажми кнопку → появятся быстрые варианты (1d10, 2d6, …) и кнопка «Своя нотация».

| Действие | Описание |
|---|---|
| Нажать `1d10` | Немедленный бросок |
| Нажать `✏️ Своя нотация` | Ввести нотацию вручную |
| `/roll 2d6+3` | Прямой бросок из команды |

Поддерживаемый формат: `NdX`, `NdX+Y`, `NdX-Y` (например `3d10-2`)

### 👤 НПС

Нажми кнопку → выбери роль из инлайн-клавиатуры или нажми «Случайно».

Каждый НПС включает: имя, ник, роль, ранг, 9 статов, киберварь, снаряжение, характер, мотивацию.

Команда: `/npc` или `/npc Solo`

### ⚠️ Энкаунтер

Нажми кнопку → выбери уровень опасности:

| Кнопка | Уровень | Описание |
|---|---|---|
| 🟢 Safe | Безопасный | Корпоративные зоны |
| 🟡 Moderate | Умеренный | Смешанные районы |
| 🟠 Dangerous | Опасный | Территория банд |
| 🔴 Warzone | Зона боёв | Активный конфликт |

Команда: `/encounter` или `/encounter warzone`

### 💰 Лут

Нажми кнопку → выбери уровень богатства:
`💸 Poor` / `🔫 Street` / `🕵️ Professional` / `💎 Wealthy`

Команда: `/loot` или `/loot wealthy`

### 📋 Персонажи

Показывает список твоих персонажей с кнопками **👁 Посмотреть** и **🗑 Удалить** для каждого.

**Авторизация:** каждый Telegram-пользователь видит только своих персонажей.
Владение проверяется через Telegram ID — получить чужие данные невозможно.

### ➕ Новый персонаж

Многошаговый диалог:
1. Бот просит ввести **имя** → ты пишешь текстом
2. Бот показывает **инлайн-клавиатуру с ролями** → ты выбираешь кнопкой
3. Персонаж создаётся с автоматически сгенерированными статами

---

## Веб-интерфейс ГМ

URL: **http://127.0.0.1:8000/gm/**  
Авторизация: логин/пароль от `manage.py createsuperuser`

| Страница | URL | Описание |
|---|---|---|
| Дашборд | `/gm/` | Статистика: кол-во игроков, персонажей, последние записи |
| Игроки | `/gm/players/` | Таблица всех Telegram-пользователей с кол-вом персонажей |
| Персонажи игрока | `/gm/players/<telegram_id>/` | Полные карточки персонажей |
| Инструменты | `/gm/tools/` | Генераторы НПС, энкаунтеров, лута, бросок кубиков |
| Django Admin | `/admin/` | Полный CRUD по всем моделям |

---

## GM-инструменты (Python API)

Все генераторы можно использовать напрямую из Python, независимо от бота:

```python
from gm_tools.dice_roller import roll, roll_cp2020_check
from gm_tools.npc_generator import generate_npc
from gm_tools.encounter import generate_encounter
from gm_tools.loot import generate_loot

# Бросок кубиков
result = roll("2d6+3")
print(result)  # 2d6+3: [4 + 2] + 3 = **9**

# Проверка навыка CP2020: 1d10 + стат + навык vs сложность
check = roll_cp2020_check(stat=7, skill=4, difficulty=15)
# {'roll': 6, 'stat': 7, 'skill': 4, 'total': 17, 'difficulty': 15, 'success': True}

# Генерация НПС
npc = generate_npc(role="Solo", rank="Elite")
print(npc.summary())

# Случайный энкаунтер
enc = generate_encounter("warzone")
print(enc.summary())

# Лут
loot = generate_loot("professional", num_items=3)
print(loot.summary())
```

---

## Тесты

```bash
# gm_tools тесты (pytest)
python -m pytest tests/test_dice_roller.py tests/test_npc_generator.py tests/test_encounter.py -v

# Django ORM тесты
python manage.py test tests.test_models --verbosity=2
```

Ожидаемый результат: **47 pytest + 13 Django = 60 тестов, все зелёные**.
