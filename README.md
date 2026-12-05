# 🛰 EyeNet Search Bot

[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Telegram Bot API](https://img.shields.io/badge/Telegram-Bot%20API-2CA5E0.svg)](https://core.telegram.org/bots/api)

Telegram-бот с интерфейсом поискового сервиса: анимация поиска, отчёты по разным
типам запросов, тарифы, суточные лимиты и профиль пользователя. Работает
кроссплатформенно — на Windows и на Android через Termux.

> Все результаты генерируются локально, бот не обращается к внешним источникам.

## Возможности

- 🔍 **Распознавание запроса** — телефон, email, ник, ФИО, госномер РФ, IPv4.
- ⏳ **Анимация поиска** — одно сообщение плавно обновляется от подключения к узлам до готового отчёта.
- 🧩 **Детерминированные отчёты** — одинаковый запрос всегда даёт одинаковый результат.
- 🔒 **Маскирование чувствительных полей** — паспорт, СНИЛС, адрес и карта показываются только маской.
- 📊 **Суточные лимиты** — настраиваемое число бесплатных запросов, сброс в 00:00 МСК.
- 💎 **Тарифы Premium** — интерфейс выбора тарифа и имитация платёжного шлюза.
- 👤 **Профиль** — ID, дата регистрации, расход лимита и реферальная ссылка.
- 🛠 **Скрытые админ-команды** — `/stats` и `/newyear` только для администратора.
- 🌍 **Кроссплатформенность** — Windows и Termux, только чистый Python.

## Скриншоты

> 📸 Здесь появятся скриншоты: главное меню, анимация поиска, отчёт, экран тарифов.

<!--
![Меню](docs/screenshots/menu.png)
![Поиск](docs/screenshots/search.png)
![Отчёт](docs/screenshots/report.png)
![Premium](docs/screenshots/premium.png)
-->

## Как это работает

Бот принимает запрос, определяет его тип регулярными выражениями и формирует
отчёт с помощью `Faker` (локаль `ru_RU`). Seed генератора вычисляется из
нормализованного запроса через `hashlib`, поэтому результат воспроизводим между
запусками. Чувствительные поля выводятся только в виде маски с пометкой
«Доступно в Premium».

## Требования

- Python **3.10+**
- Токен бота от [@BotFather](https://t.me/BotFather)

Зависимости ставятся в виртуальное окружение автоматически:

- `python-telegram-bot` (v21+, async)
- `Faker`
- `python-dotenv`

## Установка

### Termux (Android, одной командой)

```bash
pkg update -y && pkg install -y python git && git clone https://github.com/GovnocoderAI/eyenet-search-bot.git && cd eyenet-search-bot && python install.py && python setup.py
```

### Windows

```powershell
git clone https://github.com/GovnocoderAI/eyenet-search-bot.git
cd eyenet-search-bot
python install.py
python setup.py
run.bat
```

### Linux

```bash
git clone https://github.com/GovnocoderAI/eyenet-search-bot.git
cd eyenet-search-bot
python3 install.py
python3 setup.py
chmod +x run.sh && ./run.sh
```

## Настройка

`install.py` создаёт `.venv` и ставит зависимости. `setup.py` — интерактивный
мастер: проверяет токен через `getMe`, спрашивает `ADMIN_ID`, число бесплатных
запросов и название сервиса, затем записывает `.env`.

```env
BOT_TOKEN=123456789:AA...
ADMIN_ID=123456789
FREE_REQUESTS=3
SERVICE_NAME="🛰 EyeNet Search"
```

## Запуск

| Платформа | Команда |
|-----------|---------|
| Windows | `run.bat` |
| Termux / Linux | `./run.sh` |
| Вручную | `python main.py` |

`main.py` при необходимости сам перезапускается интерпретатором из `.venv`.

### Работа в фоне на Termux

```bash
termux-wake-lock
tmux new -s eyenet
./run.sh
# отсоединиться: Ctrl+B, затем D
```

Также отключите оптимизацию батареи для Termux в настройках Android, иначе
система может усыплять процесс. Альтернатива без tmux:

```bash
nohup ./run.sh &
```

## Команды

| Команда | Доступ | Описание |
|---------|--------|----------|
| `/start` | все | Главное меню |
| `/stats` | ADMIN_ID | Пользователи, запросы, нажатия «Оплатить» |
| `/newyear` | ADMIN_ID | Праздничное поздравление с кнопкой «Переслать» |

## Структура проекта

```
eyenet-search-bot/
├── main.py            # точка входа, авто-перезапуск в .venv
├── install.py         # установка окружения
├── setup.py           # мастер первичной настройки (не setuptools)
├── run.bat / run.sh   # запуск на Windows / Termux
├── app/
│   ├── config.py      # конфигурация из .env
│   ├── db.py          # SQLite, лимиты, счётчики
│   ├── texts.py       # тексты интерфейса
│   ├── keyboards.py   # инлайн-клавиатуры
│   ├── handlers/      # start, search, profile, premium, admin
│   └── services/      # detector, generator, animation
└── tests/             # pytest
```

## Тесты

```bash
# Windows
.venv\Scripts\python -m pytest -q
# Termux / Linux
.venv/bin/python -m pytest -q
```

## Лицензия

[MIT](LICENSE)
