"""
Pydantic-модель сделки
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel


class Deal(BaseModel):
    id: Optional[int] = None
    user_id: int
    name: str
    amount: Decimal
    status: str
    created_at: Optional[datetime] = None
