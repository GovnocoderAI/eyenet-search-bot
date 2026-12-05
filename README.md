# 🛰 EyeNet Search Bot

[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Telegram Bot API](https://img.shields.io/badge/Telegram-Bot%20API-2CA5E0.svg)](https://core.telegram.org/bots/api)

Telegram-бот с интерфейсом поискового сервиса: расширенный поиск, деанонимизация,
анализ ссылок, фото-движок, разбор текстовых файлов, магазин кредитов и Premium,
кошелёк, история отчётов и рефералы. Работает кроссплатформенно — Windows и Android (Termux).

> **Важно:** все данные синтетические и генерируются локально. Бот не обращается к
> внешним источникам. Платежи, Stars и крипто-кошельки — **имитация**: реальные
> списания не производятся, адреса и суммы вымышлены.

## Возможности

- 🔍 **Поиск** — телефон, email, ник, ФИО, госномер РФ, IPv4 и ссылки.
- 🧬 **Деанонимизация** — синтетическая связка личности, алиасов и аккаунтов.
- 🔗 **По ссылке** — WHOIS-подобные данные, хостинг, SSL, стек, упоминания.
- 🖼 **Фото-движок** — «обратный поиск» по метаданным изображения.
- 📄 **Анализ файла** — парсит `.txt/.csv/.log` и находит совпадения с «базами».
- ⏳ **Анимация** — живой процесс поиска с этапами и метриками.
- 🧮 **Богатые отчёты** — ID с последовательностью, confidence, risk, источники, агрегаты.
- 🧬 **Согласованность** — все поля отчёта относятся к одной синтетической персоне: имя, ники, email, телефон, адрес и документы не противоречат друг другу, а маски — производные от полных значений.
- 🔒 **Скрытые поля** — маски; открываются за кредиты или в Premium.
- 💎 **Магазин** — кредиты и Premium; оплата Stars/BTC/ETH/TRX/TON (имитация).
- 💰 **Кошелёк** — баланс кредитов, статус Premium, история счетов.
- 📂 **Мои отчёты** — история с повторным открытием.
- 🎁 **Рефералы** — ссылка и счётчик приглашённых.
- 📡 **Статус сети** — динамическая панель состояния.
- 🛠 **Админ-команды** — `/stats`, `/newyear` только для ADMIN_ID.

## Скриншоты

> 📸 Здесь появятся скриншоты: главное меню, поиск, отчёт, инструменты, магазин, кошелёк.

<!--
![Меню](docs/screenshots/menu.png)
![Поиск](docs/screenshots/search.png)
![Отчёт](docs/screenshots/report.png)
![Инструменты](docs/screenshots/tools.png)
![Магазин](docs/screenshots/shop.png)
-->

## Как это работает

Бот принимает запрос, определяет его тип регулярными выражениями и формирует
синтетический отчёт с помощью `Faker` (`ru_RU`). Seed вычисляется из нормализованного
запроса через `hashlib`, поэтому результат воспроизводим между запусками. Файлы
анализируются реальным парсером (телефоны, email, ники, ФИО, номера, IP, ссылки,
карты), после чего совпадения дополняются синтетическими метаданными.

Платёжные экраны только имитируют шлюз: реальные Telegram Payments/Stars и крипто-
транзакции не инициируются.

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
HISTORY_LIMIT=20
MAX_FILE_KB=1024
PAYMENT_SUCCESS_CHANCE=0.10
PAYMENT_FAIL_CHANCE=0.25
STARTING_CREDITS=0
```

`PAYMENT_SUCCESS_CHANCE` и `PAYMENT_FAIL_CHANCE` задают стартовую имитацию оплаты
(по умолчанию ~10% «успех», ~25% «отказ»). Счёт «дозревает»: шанс успеха растёт со
временем и числом проверок, а примерно через 3 минуты платёж подтверждается
гарантированно. Отказы возможны только в первые секунды.

## Запуск

| Платформа | Команда |
|-----------|---------|
| Windows | `run.bat` |
| Termux / Linux | `./run.sh` |
| Вручную | `python main.py` |

`main.py` при необходимости сам перезапускается интерпретатором из `.venv`.

> С одним токеном может работать только **один** экземпляр бота. Если запустить
> второй, Telegram вернёт `Conflict: terminated by other getUpdates request`.

### Работа в фоне на Termux

```bash
termux-wake-lock
tmux new -s eyenet
./run.sh
# отсоединиться: Ctrl+B, затем D
```

Также отключите оптимизацию батареи для Termux в настройках Android. Альтернатива:

```bash
nohup ./run.sh &
```

## Команды

| Команда | Доступ | Описание |
|---------|--------|----------|
| `/start` | все | Главное меню |
| `/stats` | ADMIN_ID | Пользователи, запросы, отчёты, счета, Premium |
| `/newyear` | ADMIN_ID | Праздничное поздравление с кнопкой «Переслать» |

## Структура проекта

```
eyenet-search-bot/
├── main.py              # точка входа, авто-перезапуск в .venv
├── install.py           # установка окружения
├── setup.py             # мастер первичной настройки (не setuptools)
├── run.bat / run.sh     # запуск на Windows / Termux
├── app/
│   ├── config.py        # конфигурация из .env
│   ├── db.py            # SQLite: лимиты, отчёты, счета, кредиты, Premium, рефералы
│   ├── texts.py         # тексты интерфейса
│   ├── keyboards.py     # инлайн-клавиатуры
│   ├── handlers/        # start, search, tools, media, shop, wallet, history,
│   │                    #   reportview, referrals, network, profile, admin
│   └── services/        # detector, generator, render, deanon, linksearch,
│                        #   photo, fileanalysis, payments, animation, fakedata, persona
└── tests/               # pytest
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
