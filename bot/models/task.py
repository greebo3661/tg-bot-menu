"""
Pydantic-модель задачи
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class Task(BaseModel):
    id: Optional[int] = None
    user_id: int
    name: str
    time: str
    created_at: Optional[datetime] = None
