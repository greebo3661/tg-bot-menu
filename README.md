# 💼 Sales Manager Bot

Telegram-бот для менеджеров по продажам на Aiogram 3 с FSM, воронкой продаж и AI-мотивацией.

## Возможности

- 📋 **Задачи** — создание задач с дедлайнами, удаление
- 💼 **Сделки** — воронка продаж из 8 этапов, смена статусов
- 📊 **Аналитика** — конверсия, средний чек, статистика
- ✨ **AI-мотивация** — мотивационные фразы через LLM API
- 🔍 **Логирование** — все действия пишутся в лог
- 🏥 **Healthcheck** — endpoint для мониторинга

## Стек

- Python 3.11
- Aiogram 3.15
- PostgreSQL 17
- Redis 7
- Docker Compose

## Воронка продаж

🆕 Новая
↓
🔍 Квалификация
↓
📊 Презентация
↓
🤝 Переговоры
↓
📝 Договор
↓
💳 Оплата
↓
✅ Закрыта / ❌ Отменена

text

## Команды бота

- `/start` — главное меню
- `/stats` — статистика по сделкам и задачам
- `/help` — справка

## Установка

1. Скопируйте `.env.example` в `.env`:
```bash
cp .env.example .env
Отредактируйте .env — добавьте токены:

bash
TELEGRAM_TOKEN=your_bot_token
LLM_API_KEY=your_llm_key  # опционально
Запустите:

bash
docker compose up -d --build
Проверьте логи:

bash
docker compose logs -f bot
Healthcheck:

bash
curl http://localhost:8080/health
Управление
bash
# Запуск
docker compose up -d --build

# Логи
docker compose logs -f bot

# Перезапуск
docker compose restart bot

# Остановка
docker compose down

# Проверка БД
docker compose exec postgres psql -U sales_bot -d sales_bot_db -c "SELECT COUNT(*) FROM tasks;"
Структура БД
Таблица tasks
id — ID задачи

user_id — Telegram user ID

name — название задачи

time — дедлайн

created_at — дата создания

Таблица deals
id — ID сделки

user_id — Telegram user ID

name — название сделки

amount — сумма (DECIMAL)

status — статус в воронке

created_at — дата создания

Лицензия
MIT
