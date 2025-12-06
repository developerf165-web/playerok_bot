"""
ПРОЦЕССОР 2: Проверка авторизации на Playerok
Переход на профиль и проверка валидности cookies
"""
import asyncio
from playwright.async_api import Page


import logging

async def check_authorization_on_playerok(page: Page, account_name: str):
    """
    Проверка авторизации на Playerok
    ...
    """
    logging.info(f"[{account_name}] [Processor 2] 🔐 ПРОВЕРКА АВТОРИЗАЦИИ")
    
    profile_url = "https://playerok.com/profile"
    
    logging.info(f"[{account_name}] [Processor 2] 🔗 Перехожу на: {profile_url}")
    
    try:
        await page.goto(profile_url, timeout=60000)
        
        logging.info(f"[{account_name}] [Processor 2] ⏳ Жду загрузки страницы (3 сек)...")
        await asyncio.sleep(3)
        
        # Получаем текущий URL
        current_url = page.url
        
        logging.info(f"[{account_name}] [Processor 2] 📍 Текущий URL: {current_url}")
        
    except Exception as e:
        logging.error(f"[{account_name}] [Processor 2] ❌ Ошибка при переходе: {e}")
        return False, "error"
    
    logging.info(f"[{account_name}] [Processor 2] 🔍 Анализирую URL...")
    
    url_lower = current_url.lower()
    
    # Проверяем на редирект на login/auth
    if "login" in url_lower:
        logging.warning(f"[{account_name}] [Processor 2] ❌ Перенаправлен на LOGIN! Cookies истекли.")
        return False, current_url
    
    if "auth" in url_lower:
        logging.warning(f"[{account_name}] [Processor 2] ❌ Перенаправлен на AUTH! Требуется авторизация.")
        return False, current_url
    
    # Проверяем что остались на profile
    if "profile" in url_lower or "dashboard" in url_lower:
        logging.info(f"[{account_name}] [Processor 2] ✅ Остались на странице профиля. Авторизация действительна!")
        return True, current_url
    
    # Неизвестный URL
    logging.warning(f"[{account_name}] [Processor 2] ⚠️ Неожиданный URL: {current_url}. Предполагаю что авторизация НЕ прошла.")
    
    # LOGGING FOR DEBUGGING
    try:
        title = await page.title()
        logging.debug(f"[{account_name}] [Processor 2] 📄 Title: {title}")
        content = await page.content()
        logging.debug(f"[{account_name}] [Processor 2] 🐛 HTML DUMP (first 500 chars):\n{content[:500]}...")
    except:
        pass
    
    return False, current_url
