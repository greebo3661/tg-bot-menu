"""
CRUD для сделок
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List
import asyncpg
from auth import verify_telegram_webapp
from schemas import DealCreate, DealUpdate, DealResponse
from main import get_db_pool

router = APIRouter()

@router.get("/", response_model=List[DealResponse])
async def get_deals(
    user: dict = Depends(verify_telegram_webapp),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    """Получить все сделки пользователя"""
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT id, name, amount, status, created_at FROM deals WHERE user_id = $1 ORDER BY created_at DESC",
            user["user_id"]
        )
        return [dict(row) for row in rows]

@router.post("/", response_model=DealResponse)
async def create_deal(
    deal: DealCreate,
    user: dict = Depends(verify_telegram_webapp),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    """Создать новую сделку"""
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO deals (user_id, name, amount, status, created_at)
            VALUES ($1, $2, $3, $4, NOW())
            RETURNING id, name, amount, status, created_at
            """,
            user["user_id"], deal.name, deal.amount, deal.status
        )
        return dict(row)

@router.patch("/{deal_id}", response_model=DealResponse)
async def update_deal_status(
    deal_id: int,
    deal_update: DealUpdate,
    user: dict = Depends(verify_telegram_webapp),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    """Обновить статус сделки"""
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            UPDATE deals 
            SET status = $1 
            WHERE id = $2 AND user_id = $3
            RETURNING id, name, amount, status, created_at
            """,
            deal_update.status, deal_id, user["user_id"]
        )
        
        if not row:
            raise HTTPException(status_code=404, detail="Deal not found")
        
        return dict(row)

@router.delete("/{deal_id}")
async def delete_deal(
    deal_id: int,
    user: dict = Depends(verify_telegram_webapp),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    """Удалить сделку"""
    async with pool.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM deals WHERE id = $1 AND user_id = $2",
            deal_id, user["user_id"]
        )
        
        if result == "DELETE 0":
            raise HTTPException(status_code=404, detail="Deal not found")
        
        return {"status": "deleted", "id": deal_id}
