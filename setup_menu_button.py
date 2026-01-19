#!/usr/bin/env python3
import asyncio
import os
from aiogram import Bot
from dotenv import load_dotenv

load_dotenv()

async def setup_menu_button():
    bot = Bot(token=os.getenv("TELEGRAM_TOKEN"))
    
    await bot.set_chat_menu_button(
        menu_button={
            "type": "web_app",
            "text": "🚀 Sales Manager",
            "web_app": {"url": "https://tg-wa1.artifitial.ru"}
        }
    )
    
    print("✅ Menu Button настроен!")
    await bot.session.close()

asyncio.run(setup_menu_button())
