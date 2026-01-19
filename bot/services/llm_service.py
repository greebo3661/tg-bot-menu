"""
Сервис работы с LLM Orchestra (qwen3-14b) + переключение модели
"""
import asyncio
import aiohttp
import logging
import re
from typing import List, Dict, Optional
from config import settings

logger = logging.getLogger(__name__)

# Кэш активной модели
_active_model = None


class LLMService:
    def __init__(self):
        self.base_url = settings.LLM_URL.rstrip('/')
        self.api_key = settings.LLM_API_KEY
        self.model = settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS
        self.switch_url = f"{self.base_url}/switch"
        self.switch_wait_sec = 15
        self.retry_attempts = 5
        self.retry_delay = 5

    async def switch_model(self, model: str) -> bool:
        """Переключение модели в LLM Orchestra"""
        global _active_model
        
        if _active_model == model:
            logger.info(f"Model {model} already active (cached)")
            return True
        
        url = f"{self.switch_url}/{model}"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status != 200:
                        logger.error(f"Switch model failed: HTTP {resp.status}")
                        return False
                    
                    data = await resp.json()
                    status = data.get("status") or data.get("model")
                    logger.info(f"Switch to {model}: {status}")
                    
                    if status == "already_active":
                        _active_model = model
                        return True
                    
                    logger.info(f"Waiting {self.switch_wait_sec}s for model to load...")
                    await asyncio.sleep(self.switch_wait_sec)
                    _active_model = model
                    return True
                    
        except Exception as e:
            logger.error(f"Switch model exception: {e}")
            return False

    def extract_motivation_from_reasoning(self, reasoning: str) -> Optional[str]:
        """Извлечение мотивационной фразы из reasoning"""
        # Ищем фразы в кавычках
        quotes = re.findall(r'"([^"]{20,200})"', reasoning)
        if quotes:
            # Берём первую найденную фразу в кавычках
            return quotes[0]
        
        # Ищем фразы после двоеточия
        colons = re.findall(r':\s*"?([А-ЯA-Z][^.!?]{20,200}[.!?])"?', reasoning)
        if colons:
            return colons[0].strip('"')
        
        # Берём последние 2 предложения
        sentences = [s.strip() for s in reasoning.split('.') if s.strip() and len(s.strip()) > 20]
        if len(sentences) >= 2:
            return '. '.join(sentences[-2:]) + '.'
        elif sentences:
            return sentences[-1] + '.'
        
        return None

    async def ask_llm_robust(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        timeout: int = 120
    ) -> Optional[str]:
        """Робастный запрос к LLM с переключением модели и ретраями"""
        if not await self.switch_model(self.model):
            logger.error("Failed to switch model")
            return None
        
        url = f"{self.base_url}/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or self.temperature,
            "max_tokens": max_tokens or self.max_tokens
        }

        for attempt in range(self.retry_attempts):
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post(
                        url,
                        json=payload,
                        headers=headers,
                        timeout=aiohttp.ClientTimeout(total=timeout)
                    ) as resp:
                        data = await resp.json()
                        
                        # Проверка на ошибку
                        if "error" in data:
                            error_msg = data["error"].get("message", "")
                            error_code = data["error"].get("code", 0)
                            
                            if error_code == 503 or "Loading model" in error_msg:
                                logger.warning(f"Attempt {attempt+1}/{self.retry_attempts}: Model loading - {error_msg}")
                                if attempt < self.retry_attempts - 1:
                                    await asyncio.sleep(self.retry_delay)
                                    continue
                                else:
                                    logger.error("Model still loading after all retries")
                                    return None
                            else:
                                logger.error(f"LLM API error: {data['error']}")
                                return None
                        
                        # Успешный ответ
                        if resp.status == 200 and "choices" in data and data["choices"]:
                            msg = data["choices"][0].get("message", {})
                            
                            # Приоритет: content, fallback на reasoning с умным парсингом
                            content = msg.get("content", "").strip()
                            reasoning = msg.get("reasoning_content", "").strip()
                            
                            if content:
                                logger.info(f"LLM response OK ({len(content)} chars from content)")
                                return content
                            elif reasoning:
                                logger.warning(f"LLM returned only reasoning ({len(reasoning)} chars), extracting answer")
                                extracted = self.extract_motivation_from_reasoning(reasoning)
                                if extracted:
                                    logger.info(f"Extracted motivation: {extracted[:50]}...")
                                    return extracted
                                # Fallback: последние 150 символов
                                return reasoning[-150:].strip()
                            else:
                                logger.error(f"LLM response empty: {data}")
                                return None
                        
                        # HTTP 503
                        if resp.status == 503:
                            logger.warning(f"Attempt {attempt+1}/{self.retry_attempts}: HTTP 503 - Model loading")
                            if attempt < self.retry_attempts - 1:
                                await asyncio.sleep(self.retry_delay)
                                continue
                            else:
                                return None
                        
                        logger.error(f"LLM API unexpected response {resp.status}: {data}")
                        return None

            except asyncio.TimeoutError:
                logger.error(f"Attempt {attempt+1}/{self.retry_attempts}: Timeout after {timeout}s")
                if attempt < self.retry_attempts - 1:
                    await asyncio.sleep(self.retry_delay)
                    continue
                else:
                    return None
            except aiohttp.ClientError as e:
                logger.error(f"LLM request failed: {e}")
                return None
            except Exception as e:
                logger.error(f"Unexpected error in ask_llm_robust: {e}")
                return None
        
        return None

    async def generate_motivation(self) -> str:
        """Генерация мотивационной фразы через LLM"""
        # Более короткий промпт - просим напрямую фразу
        messages = [
            {"role": "user", "content": "Напиши короткую (1-2 предложения) энергичную мотивационную фразу для менеджера по продажам. Верни только саму фразу, без объяснений."}
        ]

        response = await self.ask_llm_robust(messages, temperature=0.9, max_tokens=4000)
        return response or "Ты сможешь закрыть эту сделку! 💪"


# Глобальный экземпляр
llm = LLMService()
