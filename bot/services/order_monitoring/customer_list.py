"""
Рӯйхати муштариён
Гирифтани маълумот аз чатҳо
"""
import asyncio
from playwright.async_api import Page
from bot.services.order_monitoring.logger import OrderLogger
from bot.services.order_monitoring.selectors import *


async def get_customers_from_chats(page: Page, logger: OrderLogger) -> list:
    """
    Гирифтани рӯйхати муштариён аз чатҳо
    БО ДАСТГИРИИ ПАГИНАТСИЯ ВА СКРОЛЛ
    
    Args:
        page: Саҳифаи Playwright
        logger: Логгер
        
    Returns:
        list: Рӯйхати муштариён
    """
    try:
        logger.debug("Рафтан ба саҳифаи чатҳо...")
        
        # Ба саҳифаи чат
        await page.goto("https://playerok.com/chats", wait_until="domcontentloaded", timeout=15000)
        await asyncio.sleep(3)
        
        # Скролл то охир барои бор кардани ҳамаи чатҳо
        logger.debug("Скролл кардан барои бор кардани ҳамаи чатҳо...")
        previous_count = 0
        max_scrolls = 10  # Максимум 10 маротиба скролл
        
        for i in range(max_scrolls):
            # Гирифтани миқдори ҷорӣ
            chats = await page.query_selector_all(CHAT_ITEM_SELECTOR)
            current_count = len(chats)
            
            logger.debug(f"Скролл {i+1}: {current_count} чат")
            
            # Агар миқдор иваз нашуд, тамом
            if current_count == previous_count and current_count > 0:
                logger.debug("Ҳамаи чатҳо бор шуданд")
                break
            
            previous_count = current_count
            
            # Скролл то охир
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await asyncio.sleep(2)
        
        # Гирифтани ҳамаи чатҳо
        chats = await page.query_selector_all(CHAT_ITEM_SELECTOR)
        
        if not chats:
            logger.debug("Чатҳо ёфт нашуданд")
            return []
        
        logger.info(f"Ҳамагӣ ёфт шуд: {len(chats)} чат")
        
        customers = []
        for chat in chats:  # Ҳамаи чатҳо
            customer_data = await parse_customer_element(chat, logger)
            if customer_data:
                customers.append(customer_data)
        
        logger.info(f"Парс шуд {len(customers)} муштарӣ")
        return customers
        
    except Exception as e:
        logger.error(f"Хатогӣ дар гирифтани муштариён: {e}")
        return []


async def parse_customer_element(element, logger: OrderLogger) -> dict:
    """
    Парсинги маълумоти муштарӣ
    
    Args:
        element: Элементи чат
        logger: Логгер
        
    Returns:
        dict: Маълумоти муштарӣ
    """
    try:
        # Номи муштарӣ
        name_elem = await element.query_selector(CUSTOMER_NAME_SELECTOR)
        name = await name_elem.inner_text() if name_elem else "Unknown"
        
        # Охирин паём
        last_msg_elem = await element.query_selector(LAST_MESSAGE_SELECTOR)
        last_msg = await last_msg_elem.inner_text() if last_msg_elem else ""
        
        # Кӯтоҳ кардани паём
        if len(last_msg) > 50:
            last_msg = last_msg[:50] + "..."
        
        return {
            "name": name.strip(),
            "last_message": last_msg.strip()
        }
        
    except Exception as e:
        logger.debug(f"Хатогӣ дар парсинги муштарӣ: {e}")
        return None
