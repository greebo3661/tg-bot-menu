# Sales Manager Bot

Telegram-бот для менеджера по продажам и маркетолога.

## Возможности

- ➕ **Добавление задач** с названием и временем выполнения
- 📋 **Просмотр задач** с возможностью удаления
- ➕ **Добавление сделок** с суммой и статусом
- 💼 **Просмотр сделок** с возможностью изменения статуса
- ✨ **Генерация мотивации** через LLM (qwen3-14b)

## Стек

- **Aiogram 3.16** — фреймворк для Telegram
- **PostgreSQL** — хранение задач и сделок
- **Redis** — FSM Storage
- **qwen3-14b** — LLM для генерации мотивации
- **Docker Compose** — оркестрация

## Установка

1. Скопируйте `.env.example` в `.env`:
```bash
cp .env.example .env
Отредактируйте .env — добавьте TELEGRAM_TOKEN и LLM_API_KEY:

bash
nano .env
Запустите бота:

bash
docker compose up -d --build
Проверьте логи:

bash
docker compose logs -f bot
Команды
/start — Главное меню

/help — Справка

Структура БД
Таблица tasks
id — ID задачи

user_id — ID пользователя Telegram

name — Название задачи

time — Время выполнения

created_at — Дата создания

Таблица deals
id — ID сделки

user_id — ID пользователя Telegram

name — Название сделки

amount — Сумма сделки

status — Статус (В процессе, Закрыта, Отменена)

created_at — Дата создания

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
Лицензия
MIT
