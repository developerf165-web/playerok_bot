"""
Функции для поиска чата с покупателем на Playerok
"""
import asyncio
from playwright.async_api import Page
from bot.utils.playerok_selectors import (
    CHAT_SEARCH_SELECTORS,
    SEARCH_RESULT_SELECTORS,
    CHAT_LIST_SELECTORS,
    UNREAD_CHAT_SELECTORS
)
from bot.utils.chat_helpers import find_element_by_selectors, type_like_human


import logging

async def find_buyer_chat(page: Page, buyer_name: str) -> bool:
    """
    Основная функция поиска чата с покупателем
    Пробует все 3 метода по очереди
    """
    logging.info(f"[Chat-Search] 🔍 Начинаю поиск чата с '{buyer_name}'...")
    
    # 1. Поиск через поле
    if await search_chat_by_name(page, buyer_name):
        return True
        
    # 2. Поиск в списке
    if await search_chat_in_list(page, buyer_name):
        return True
        
    # 3. Открытие первого нового (крайний случай)
    if await open_first_unread_chat(page):
        logging.warning("[Chat-Search] ⚠️ Открыт первый непрочитанный (не факт что нужный)")
        return True
        
    logging.error(f"[Chat-Search] ❌ Чат с '{buyer_name}' не найден ни одним методом")
    return False

# ... update other functions similarly ...

async def search_chat_by_name(page: Page, buyer_name: str) -> bool:
    logging.info(f"[Chat-Search] 🔍 Метод 1: Поиск через search...")
    
    search_input, selector = await find_element_by_selectors(
        page,
        CHAT_SEARCH_SELECTORS,
        timeout=2000
    )
    
    if not search_input:
        logging.warning("[Chat-Search] ⚠️ Поле поиска не найдено. Dump HTML:")
        logging.debug((await page.content())[:2000])
        return False
    
    logging.info(f"[Chat-Search] ✅ Поле поиска найдено (селектор: {selector})")
    
    await search_input.click()
    await search_input.fill("")
    await type_like_human(page, buyer_name)
    await asyncio.sleep(2)
    
    first_result, result_selector = await find_element_by_selectors(
        page,
        SEARCH_RESULT_SELECTORS,
        timeout=2000,
        wait=False
    )
    
    if first_result:
        await first_result.click()
        logging.info(f"[Chat-Search] ✅ Чат найден через поиск")
        return True
    
    logging.warning("[Chat-Search] ❌ Результатов поиска нет")
    return False

async def search_chat_in_list(page: Page, buyer_name: str) -> bool:
    logging.info(f"[Chat-Search] 📋 Метод 2: Поиск в списке чатов...")
    
    all_chats = []
    for selector in CHAT_LIST_SELECTORS:
        try:
            elements = await page.query_selector_all(selector)
            if elements:
                all_chats = elements
                logging.info(f"[Chat-Search] ✅ Найдено {len(elements)} чатов в списке")
                break
        except:
            continue
    
    if not all_chats:
        logging.warning("[Chat-Search] ❌ Список чатов пуст. Dump HTML:")
        logging.debug((await page.content())[:2000])
        return False
    
    for chat_elem in all_chats[:10]:
        try:
            text = await chat_elem.inner_text()
            if buyer_name.lower() in text.lower():
                await chat_elem.click()
                logging.info(f"[Chat-Search] ✅ Чат найден в списке")
                return True
        except:
            continue
    
    logging.warning(f"[Chat-Search] ❌ Чат с '{buyer_name}' не найден в списке")
    return False

async def open_first_unread_chat(page: Page) -> bool:
    logging.warning(f"[Chat-Search] ⚠️ Метод 3: Открываю первый непрочитанный...")
    
    for selector in UNREAD_CHAT_SELECTORS:
        try:
            unread_chat = await page.query_selector(selector)
            if unread_chat:
                await unread_chat.click()
                logging.info(f"[Chat-Search] ⚠️ Открыт первый непрочитанный чат")
                return True
        except:
            continue
    
    logging.warning("[Chat-Search] ❌ Непрочитанных чатов нет")
    return False
    
    # Метод 1: Через поиск
    if await search_chat_by_name(page, buyer_name):
        return True
    
    # Метод 2: Через список
    if await search_chat_in_list(page, buyer_name):
        return True
    
    # Метод 3: Первый непрочитанный
    if await open_first_unread_chat(page):
        return True
    
    print(f"[Chat-Search] ❌ Чат с '{buyer_name}' не найден ни одним методом")
    return False
