"""
ПАРСЕР ЗАКАЗОВ 1: Переход на страницу истории заказов
Навигация к списку продаж
"""
import asyncio
from playwright.async_api import Page


import logging

async def navigate_to_orders_page(page: Page, account_name: str):
    """
    Переход на страницу истории заказов Playerok
    ...
    """
    logging.info(f"[{account_name}] [Orders Parser 1] 📋 ПЕРЕХОД К ИСТОРИИ ЗАКАЗОВ")
    
    # URL страницы с заказами
    orders_url = "https://playerok.com/profile/history"
    
    logging.info(f"[{account_name}] [Orders Parser 1] 🔗 Перехожу на: {orders_url}")
    
    try:
        # Переход
        await page.goto(orders_url, timeout=60000)
        
        logging.info(f"[{account_name}] [Orders Parser 1] ⏳ Жду загрузки страницы...")
        await asyncio.sleep(3)
        
        # Проверяем текущий URL
        current_url = page.url
        logging.info(f"[{account_name}] [Orders Parser 1] 📍 Текущий URL: {current_url}")
        
        # Проверка на редирект
        if "login" in current_url.lower() or "auth" in current_url.lower():
            logging.warning(f"[{account_name}] [Orders Parser 1] ❌ Перенаправлен на авторизацию!")
            return False
        
        # Получаем заголовок страницы
        try:
            title = await page.title()
            logging.info(f"[{account_name}] [Orders Parser 1] 📄 Заголовок: {title}")
        except:
            logging.warning(f"[{account_name}] [Orders Parser 1] ⚠️ Не удалось получить заголовок")
            
        logging.info(f"[{account_name}] [Orders Parser 1] ✅ СТРАНИЦА ЗАГРУЖЕНА")
        
        return True
        
    except Exception as e:
        logging.error(f"[{account_name}] [Orders Parser 1] ❌ Ошибка при переходе: {e}")
        return False
