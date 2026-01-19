"""
Сервис работы с PostgreSQL через asyncpg
"""
import asyncpg
import logging
from typing import List, Optional
from config import settings
from models.task import Task
from models.deal import Deal

logger = logging.getLogger(__name__)


class DatabaseService:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None

    async def init_pool(self):
        """Инициализация пула соединений"""
        try:
            self.pool = await asyncpg.create_pool(
                settings.DATABASE_URL,
                min_size=2,
                max_size=10,
                command_timeout=60
            )
            logger.info("✅ Database pool initialized")
        except Exception as e:
            logger.error(f"❌ Failed to initialize database pool: {e}")
            raise

    async def close_pool(self):
        """Закрытие пула соединений"""
        if self.pool:
            await self.pool.close()
            logger.info("Database pool closed")

    # ==================== ЗАДАЧИ ====================

    async def add_task(self, user_id: int, name: str, time: str) -> int:
        """Добавить задачу"""
        async with self.pool.acquire() as conn:
            task_id = await conn.fetchval(
                "INSERT INTO tasks (user_id, name, time) VALUES ($1, $2, $3) RETURNING id",
                user_id, name, time
            )
            logger.info(f"Task {task_id} added for user {user_id}")
            return task_id

    async def get_tasks(self, user_id: int) -> List[Task]:
        """Получить все задачи пользователя"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT id, user_id, name, time, created_at FROM tasks WHERE user_id = $1 ORDER BY created_at DESC",
                user_id
            )
            return [Task(**dict(row)) for row in rows]

    async def delete_task(self, task_id: int, user_id: int) -> bool:
        """Удалить задачу"""
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM tasks WHERE id = $1 AND user_id = $2",
                task_id, user_id
            )
            deleted = result.split()[-1] == "1"
            if deleted:
                logger.info(f"Task {task_id} deleted by user {user_id}")
            return deleted

    # ==================== СДЕЛКИ ====================

    async def add_deal(self, user_id: int, name: str, amount: float, status: str) -> int:
        """Добавить сделку"""
        async with self.pool.acquire() as conn:
            deal_id = await conn.fetchval(
                "INSERT INTO deals (user_id, name, amount, status) VALUES ($1, $2, $3, $4) RETURNING id",
                user_id, name, amount, status
            )
            logger.info(f"Deal {deal_id} added for user {user_id}")
            return deal_id

    async def get_deals(self, user_id: int) -> List[Deal]:
        """Получить все сделки пользователя"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT id, user_id, name, amount, status, created_at FROM deals WHERE user_id = $1 ORDER BY created_at DESC",
                user_id
            )
            return [Deal(**dict(row)) for row in rows]

    async def update_deal_status(self, deal_id: int, user_id: int, new_status: str) -> bool:
        """Изменить статус сделки"""
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                "UPDATE deals SET status = $1 WHERE id = $2 AND user_id = $3",
                new_status, deal_id, user_id
            )
            updated = result.split()[-1] == "1"
            if updated:
                logger.info(f"Deal {deal_id} status updated to '{new_status}' by user {user_id}")
            return updated


# Глобальный экземпляр
db = DatabaseService()
