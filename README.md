# 💼 Sales Manager Bot

Telegram Web App для менеджеров по продажам: задачи, воронка продаж, статистика и AI-мотивация.

## Возможности

- 📋 **Задачи** — CRUD с дедлайнами через Web App
- 💼 **Сделки** — воронка продаж из 8 этапов, визуализация
- 📊 **Аналитика** — конверсия, средний чек, графики
- ✨ **AI-мотивация** — генерация через внешний LLM API
- 🏥 **Healthcheck** — `/health` endpoint для мониторинга

## Архитектура

```
├── bot/          # Telegram бот (aiogram 3 + FSM)
├── api/          # FastAPI backend (CRUD, auth)
├── webapp/       # Frontend (Telegram Web App)
├── postgres      # База данных
└── redis         # FSM storage
```

**Стек:**
- Python 3.11 + Aiogram 3.15
- FastAPI + Pydantic
- PostgreSQL 17 + Redis 7
- Docker Compose

## Воронка продаж

```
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
```

## Установка

### 1. Клонируй и настрой окружение

```bash
git clone https://github.com/greebo3661/tg-bot-menu.git
cd tg-bot-menu
cp .env.example .env
```

Отредактируй `.env`:

```bash
TELEGRAM_TOKEN=your_bot_token_from_botfather
TELEGRAM_BOT_SECRET=your_bot_token_again  # для initData валидации
LLM_API_URL=http://your_llm_server:8000   # опционально
LLM_API_KEY=your_llm_api_key              # опционально
```

### 2. Запусти стек

```bash
docker compose up -d --build
```

### 3. Проверь здоровье

```bash
# API backend
curl http://localhost:8002/api/health

# Web App
curl http://localhost:8003/

# Бот healthcheck
curl http://localhost:8080/health

# Логи
docker compose logs -f bot
docker compose logs -f api
```

## Настройка BotFather

### Вариант 1: Menu Button (рекомендуется)

1. Открой [@BotFather](https://t.me/BotFather)
2. `/mybots` → выбери своего бота
3. `Bot Settings` → `Menu Button` → `Edit bot menu button`
4. `Web App` → вставь URL:
   ```
   https://your-domain.com
   ```

Теперь слева от текстового поля появится кнопка меню с доступом к Web App.

### Вариант 2: Inline кнопка в `/start`

Бот автоматически отправляет кнопку при `/start`:

```python
# handlers/start.py
WebAppInfo(url="https://your-domain.com")
```

Меняй URL в коде на свой домен.

## Управление

```bash
# Запуск
docker compose up -d --build

# Логи
docker compose logs -f bot
docker compose logs -f api

# Перезапуск сервиса
docker compose restart bot
docker compose restart api

# Остановка
docker compose down

# Проверка БД
docker compose exec postgres psql -U sales_bot -d sales_bot_db -c "SELECT COUNT(*) FROM tasks;"
docker compose exec postgres psql -U sales_bot -d sales_bot_db -c "SELECT status, COUNT(*) FROM deals GROUP BY status;"
```

## API Endpoints

| Method | Endpoint | Описание |
|--------|----------|----------|
| GET | `/api/health` | Healthcheck |
| GET | `/api/tasks/` | Список задач пользователя |
| POST | `/api/tasks/` | Создать задачу |
| DELETE | `/api/tasks/{id}` | Удалить задачу |
| GET | `/api/deals/` | Список сделок |
| POST | `/api/deals/` | Создать сделку |
| PATCH | `/api/deals/{id}` | Изменить статус сделки |
| DELETE | `/api/deals/{id}` | Удалить сделку |
| GET | `/api/stats/` | Статистика (конверсия, суммы) |

**Авторизация:** Telegram `initData` в заголовке `X-Init-Data`.

## Структура БД

### Таблица `tasks`

| Поле | Тип | Описание |
|------|-----|----------|
| id | SERIAL | PK |
| user_id | BIGINT | Telegram user ID |
| name | VARCHAR(255) | Название задачи |
| time | TIMESTAMP | Дедлайн |
| created_at | TIMESTAMP | Дата создания |

### Таблица `deals`

| Поле | Тип | Описание |
|------|-----|----------|
| id | SERIAL | PK |
| user_id | BIGINT | Telegram user ID |
| name | VARCHAR(255) | Название сделки |
| amount | DECIMAL(10,2) | Сумма |
| status | VARCHAR(50) | Статус воронки |
| created_at | TIMESTAMP | Дата создания |

## Production Setup

### Nginx (reverse proxy)

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    # Web App
    location / {
        proxy_pass http://localhost:8003;
        add_header Content-Security-Policy "default-src 'self' https://telegram.org https://t.me 'unsafe-inline' 'unsafe-eval'; frame-ancestors https://web.telegram.org https://t.me;";
    }

    # API
    location /api/ {
        proxy_pass http://localhost:8002;
        proxy_set_header X-Init-Data $http_x_init_data;
    }
}
```

### Важно для Telegram Web App

- **CSP headers:** Разреши `frame-ancestors` для `web.telegram.org` и `t.me`
- **HTTPS обязателен:** Let's Encrypt или Cloudflare SSL
- **initData валидация:** API проверяет подпись через `TELEGRAM_BOT_SECRET`

## Troubleshooting

### ERR_CONNECTION_CLOSED в Telegram

**Причина:** CSP блокирует iframe.

**Решение:** Добавь в nginx конфиг:

```nginx
add_header Content-Security-Policy "frame-ancestors https://web.telegram.org https://t.me;";
```

### API возвращает 401 Unauthorized

**Причина:** Невалидный `initData` или неверный `TELEGRAM_BOT_SECRET`.

**Решение:**
1. Проверь, что `TELEGRAM_BOT_SECRET=<твой_токен_бота>`
2. В Web App смотри `window.Telegram.WebApp.initData` — он должен передаваться в заголовке

### Бот не отвечает

**Проверь:**

```bash
docker compose logs -f bot
docker compose ps  # Все контейнеры должны быть Up
```

## Лицензия

MIT
