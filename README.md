# Telegram Message Bot

Бот зберігає текстові повідомлення користувачів у SQLite базу даних.

## Стек

- **Python 3.12**
- **aiogram 3** — Telegram Bot API
- **FastAPI + uvicorn** — HTTP сервер (health check)
- **SQLAlchemy + aiosqlite** — асинхронна робота з БД
- **Pydantic Settings** — конфігурація через змінні середовища
- **Loguru** — логування
- **Docker + Docker Compose**

## Запуск

### Через Docker (рекомендовано)

```bash
cp .env.example .env
```

Відкрити `.env` і вставити токен бота (отримати у [@BotFather](https://t.me/BotFather)):

```
BOT_TOKEN=1234567890:ABCdefGhIjKlMnOpQrStUvWxYz
```

```bash
docker-compose up --build
```

### Локально без Docker

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# вставити BOT_TOKEN у .env

uvicorn app.main:app --reload
```

## Перевірка

Після запуску відкрити бота в Telegram і надіслати будь-яке текстове повідомлення.
Бот відповість: **Повідомлення збережено**

Health check: [http://localhost:8000/health](http://localhost:8000/health)

## Структура проекту

```
├── app/
│   ├── config.py        # змінні середовища
│   ├── database.py      # SQLAlchemy engine та сесія
│   ├── models.py        # модель Message
│   ├── repositories.py  # збереження в БД
│   ├── handlers.py      # обробка повідомлень
│   ├── logger.py        # налаштування loguru
│   └── main.py          # FastAPI app + polling
├── .env.example
├── docker-compose.yml
└── Dockerfile
```

## Дані

- База даних: `data/messages.db`
- Логи: `logs/app.log` (ротація кожні 10 MB, зберігаються 7 днів)
