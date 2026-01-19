"""
CRUD для задач
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List
import asyncpg
from auth import verify_telegram_webapp
from schemas import TaskCreate, TaskResponse
from main import get_db_pool

router = APIRouter()

@router.get("/", response_model=List[TaskResponse])
async def get_tasks(
    user: dict = Depends(verify_telegram_webapp),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    """Получить все задачи пользователя"""
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT id, name, time, created_at FROM tasks WHERE user_id = $1 ORDER BY created_at DESC",
            user["user_id"]
        )
        return [dict(row) for row in rows]

@router.post("/", response_model=TaskResponse)
async def create_task(
    task: TaskCreate,
    user: dict = Depends(verify_telegram_webapp),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    """Создать новую задачу"""
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO tasks (user_id, name, time, created_at)
            VALUES ($1, $2, $3, NOW())
            RETURNING id, name, time, created_at
            """,
            user["user_id"], task.name, task.time
        )
        return dict(row)

@router.delete("/{task_id}")
async def delete_task(
    task_id: int,
    user: dict = Depends(verify_telegram_webapp),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    """Удалить задачу"""
    async with pool.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM tasks WHERE id = $1 AND user_id = $2",
            task_id, user["user_id"]
        )
        
        if result == "DELETE 0":
            raise HTTPException(status_code=404, detail="Task not found")
        
        return {"status": "deleted", "id": task_id}
