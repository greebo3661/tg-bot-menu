"""
Middleware для логирования FSM-переходов
"""
import logging
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseMiddleware):
    """Логирование входящих сообщений и FSM-переходов"""
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        username = event.from_user.username or "no_username"
        text = event.text[:50] if event.text else "no_text"
        
        state = data.get("state")
        current_state = await state.get_state() if state else None
        
        logger.info(
            f"User {user_id} (@{username}) | State: {current_state} | Message: {text}"
        )
        
        return await handler(event, data)
