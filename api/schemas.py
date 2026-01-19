"""
Pydantic схемы
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class TaskCreate(BaseModel):
    name: str = Field(..., min_length=5, max_length=200)
    time: str = Field(..., min_length=3)

class TaskResponse(BaseModel):
    id: int
    name: str
    time: str
    created_at: datetime

class DealCreate(BaseModel):
    name: str = Field(..., min_length=5, max_length=200)
    amount: float = Field(..., gt=0)
    status: str = Field(default="Новая")

class DealUpdate(BaseModel):
    status: str

class DealResponse(BaseModel):
    id: int
    name: str
    amount: float
    status: str
    created_at: datetime

class StatsResponse(BaseModel):
    total_deals: int
    total_amount: float
    closed_deals: int
    closed_amount: float
    active_deals: int
    active_amount: float
    cancelled_deals: int
    conversion_rate: float
    avg_deal_amount: float
    total_tasks: int
    funnel: dict
