"""
Точка входа Telegram-бота для менеджера по продажам
"""
import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage
from redis.asyncio import Redis
from config import settings
from services.db_service import db
from middleware.logging_middleware import LoggingMiddleware
from healthcheck import create_health_server
from aiohttp import web

# Импорт роутеров
from handlers import start, tasks, deals, motivation, stats

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("logs/bot.log")
    ]
)

logger = logging.getLogger(__name__)


async def main():
    """Главная функция запуска бота"""
    
    # Инициализация Redis для FSM
    redis = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    storage = RedisStorage(redis=redis)
    
    # Инициализация БД
    await db.init_pool()
    
    # Инициализация бота
    bot = Bot(
        token=settings.TELEGRAM_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    dp = Dispatcher(storage=storage)
    
    # Регистрация middleware
    dp.message.middleware(LoggingMiddleware())
    
    # Регистрация роутеров
    dp.include_router(start.router)
    dp.include_router(stats.router)  # Добавлен stats
    dp.include_router(tasks.router)
    dp.include_router(deals.router)
    dp.include_router(motivation.router)
    
    logger.info("🚀 Starting Sales Manager Bot...")
    logger.info(f"Bot: @{(await bot.get_me()).username}")
    logger.info(f"LLM: {settings.LLM_MODEL} @ {settings.LLM_URL}")
    logger.info(f"Database: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL else 'configured'}")
    logger.info(f"Redis: {settings.REDIS_URL}")
    
    # Запуск health check сервера
    health_app, health_port = create_health_server()
    
    # Инициализация health runner
    health_runner = web.AppRunner(health_app)
    await health_runner.setup()
    health_site = web.TCPSite(health_runner, '0.0.0.0', health_port)
    await health_site.start()
    logger.info(f"✅ Health check server started on port {health_port}")

    # Удаляем webhook и старые апдейты
    await bot.delete_webhook(drop_pending_updates=True)

    
    # Удаляем webhook и старые апдейты
    await bot.delete_webhook(drop_pending_updates=True)
    
    try:
        # Запуск polling
        await dp.start_polling(
            bot,
            polling_timeout=30,
            request_timeout=120
        )
    finally:
        # Graceful shutdown
        logger.info("🛑 Shutting down...")
        await health_runner.cleanup()
        await db.close_pool()
        await redis.close()
        await bot.session.close()
        logger.info("🛑 Bot stopped")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Bot stopped by user")
