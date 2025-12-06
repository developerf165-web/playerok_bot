"""
ПРОЦЕССОР 1: Подготовка и запуск браузера с cookies
Загрузка зашифрованных cookies и инициализация сессии
"""
import json
import asyncio
from datetime import datetime
from playwright.async_api import async_playwright
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.models import Account
from bot.utils.security import decrypt_data


import logging
# ... (imports)

async def prepare_browser_with_cookies(account: Account):
    """
    Подготовка браузера с настройками и загрузка cookies
    ...
    """
    logging.info(f"[{account.name}] [Processor 1] 🔧 ПОДГОТОВКА БРАУЗЕРА")
    logging.info(f"[{account.name}] [Processor 1] 👤 Аккаунт: {account.name} (ID: {account.id})")
    
    # ЭТАП 1: ПРОВЕРКА COOKIES
    logging.info(f"[{account.name}] [Processor 1] 🍪 Проверяю наличие cookies...")
    
    if not account.cookie_data:
        logging.error(f"[{account.name}] [Processor 1] ❌ Нет cookies для аккаунта '{account.name}'")
        return None, None, None
    
    logging.info(f"[{account.name}] [Processor 1] ✅ Cookies найдены ({len(account.cookie_data)} байт)")
    
    # ЭТАП 2: РАСШИФРОВКА COOKIES
    logging.info(f"[{account.name}] [Processor 1] 🔓 Расшифровываю cookies...")
    
    try:
        decrypted = decrypt_data(account.cookie_data)
        cookies = json.loads(decrypted)
        
        logging.info(f"[{account.name}] [Processor 1] ✅ Cookies расшифрованы ({len(cookies)} шт.)")
        
    except Exception as e:
        error_msg = str(e)
        if not error_msg:
            error_msg = "Decryption failed (Likely Invalid Key)"
        logging.error(f"[{account.name}] [Processor 1] ❌ Ошибка расшифровки: {error_msg}")
        return None, None, None
    
    # ЭТАП 3: НАСТРОЙКА ПРОКСИ
    proxy_config = None
    
    if account.proxy:
        logging.info(f"[{account.name}] [Processor 1] 🌐 Настраиваю прокси: {account.proxy.ip_port}")
        
        parts = account.proxy.ip_port.split(":")
        
        if len(parts) == 4:
            # С авторизацией
            proxy_config = {
                "server": f"http://{parts[0]}:{parts[1]}", 
                "username": parts[2], 
                "password": parts[3]
            }
            logging.info(f"[{account.name}] [Processor 1] 🔐 Прокси с авторизацией")
            
        elif len(parts) == 2:
            # Без авторизации
            proxy_config = {"server": f"http://{parts[0]}:{parts[1]}"}
            logging.info(f"[{account.name}] [Processor 1] 🔓 Прокси без авторизации")
    else:
        logging.info(f"[{account.name}] [Processor 1] 📌 Прокси не используется")
    
    # ЭТАП 4: ЗАПУСК БРАУЗЕРА
    logging.info(f"[{account.name}] [Processor 1] 🌐 Запускаю браузер (Headless: True)...")
    
    try:
        p = await async_playwright().start()
        browser = await p.chromium.launch(headless=True)
        
        logging.info(f"[{account.name}] [Processor 1] ✅ Браузер запущен")
        
        # Создаем контекст с настройками
        context_args = {
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        if proxy_config:
            context_args["proxy"] = proxy_config
            logging.info(f"[{account.name}] [Processor 1] 🌐 Прокси применен к контексту")
        
        context = await browser.new_context(**context_args)
        logging.info(f"[{account.name}] [Processor 1] ✅ Контекст создан")
        
        # ЭТАП 5: ЗАГРУЗКА COOKIES
        logging.info(f"[{account.name}] [Processor 1] 🍪 Загружаю cookies в браузер...")
        
        await context.add_cookies(cookies)
        
        logging.info(f"[{account.name}] [Processor 1] ✅ Cookies загружены")
        
        # Создаем страницу
        page = await context.new_page()
        logging.info(f"[{account.name}] [Processor 1] ✅ Страница создана. БРАУЗЕР ГОТОВ.")
        
        return page, browser, context
        
    except Exception as e:
        logging.error(f"[{account.name}] [Processor 1] ❌ Ошибка запуска браузера: {e}")
        return None, None, None
