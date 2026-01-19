"""
Статистика
"""
from fastapi import APIRouter, Depends
import asyncpg
from auth import verify_telegram_webapp
from schemas import StatsResponse
from main import get_db_pool

router = APIRouter()

@router.get("/", response_model=StatsResponse)
async def get_stats(
    user: dict = Depends(verify_telegram_webapp),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    """Получить статистику пользователя"""
    async with pool.acquire() as conn:
        # Сделки
        deals = await conn.fetch(
            "SELECT amount, status FROM deals WHERE user_id = $1",
            user["user_id"]
        )
        
        # Задачи
        tasks_count = await conn.fetchval(
            "SELECT COUNT(*) FROM tasks WHERE user_id = $1",
            user["user_id"]
        )
        
        # Аналитика
        total_deals = len(deals)
        total_amount = sum(d['amount'] for d in deals)
        
        closed = [d for d in deals if d['status'] == 'Закрыта']
        closed_count = len(closed)
        closed_amount = sum(d['amount'] for d in closed)
        
        cancelled = [d for d in deals if d['status'] == 'Отменена']
        cancelled_count = len(cancelled)
        
        active_count = total_deals - closed_count - cancelled_count
        active_amount = sum(d['amount'] for d in deals if d['status'] not in ['Закрыта', 'Отменена'])
        
        conversion_rate = (closed_count / total_deals * 100) if total_deals > 0 else 0
        avg_deal = total_amount / total_deals if total_deals > 0 else 0
        
        # Воронка
        funnel = {}
        statuses = ['Новая', 'Квалификация', 'Презентация', 'Переговоры', 'Договор', 'Оплата', 'Закрыта', 'Отменена']
        for status in statuses:
            funnel[status] = len([d for d in deals if d['status'] == status])
        
        return {
            "total_deals": total_deals,
            "total_amount": total_amount,
            "closed_deals": closed_count,
            "closed_amount": closed_amount,
            "active_deals": active_count,
            "active_amount": active_amount,
            "cancelled_deals": cancelled_count,
            "conversion_rate": conversion_rate,
            "avg_deal_amount": avg_deal,
            "total_tasks": tasks_count,
            "funnel": funnel
        }
