"""
Авторизация через Telegram Web App initData
"""
import hmac
import hashlib
import json
from urllib.parse import parse_qs, unquote
from fastapi import Header, HTTPException
import os

BOT_TOKEN = os.getenv("TELEGRAM_TOKEN", "")

def verify_telegram_webapp(
    x_init_data: str = Header(None, alias="X-Init-Data")
) -> dict:
    """
    Проверяет подлинность данных от Telegram Web App
    
    Returns:
        dict: {"user_id": int, "username": str, "first_name": str}
    """
    if not x_init_data:
        raise HTTPException(status_code=401, detail="Missing X-Init-Data header")
    
    try:
        parsed = parse_qs(x_init_data)
        received_hash = parsed.get('hash', [''])[0]
        
        if not received_hash:
            raise HTTPException(status_code=401, detail="Missing hash")
        
        # Формируем data-check-string
        data_check_arr = []
        for key in sorted(parsed.keys()):
            if key != 'hash':
                value = parsed[key][0]
                data_check_arr.append(f"{key}={value}")
        
        data_check_string = '\n'.join(data_check_arr)
        
        # Генерируем secret_key
        secret_key = hmac.new(
            b"WebAppData",
            BOT_TOKEN.encode(),
            hashlib.sha256
        ).digest()
        
        # Вычисляем hash
        computed_hash = hmac.new(
            secret_key,
            data_check_string.encode(),
            hashlib.sha256
        ).hexdigest()
        
        # Проверяем
        if computed_hash != received_hash:
            raise HTTPException(status_code=401, detail="Invalid hash signature")
        
        # Извлекаем данные пользователя
        user_json = parsed.get('user', ['{}'])[0]
        user_data = json.loads(unquote(user_json))
        
        return {
            "user_id": user_data.get("id"),
            "username": user_data.get("username", ""),
            "first_name": user_data.get("first_name", "User")
        }
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=401, detail="Invalid user data format")
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Auth failed: {str(e)}")
