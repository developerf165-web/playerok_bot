"""
Модуль для автоматического ответа на сообщения в чатах Playerok
Версия: 2.1 (Рефакторинг - вынесены утилиты)
"""
import asyncio
from playwright.async_api import Page
from bot.database.models import Account
from bot.utils.playerok_selectors import (
    UNREAD_CHAT_SELECTORS,
    MESSAGE_INPUT_SELECTORS,
    OUTGOING_MESSAGE_SELECTORS,
    SEND_BUTTON_SELECTORS,
    PLAYEROK_CHAT_URL
)
from bot.utils.chat_helpers import (
    find_element_by_selectors,
    type_like_human,
    click_like_human,
    clear_input_field,
    send_message,
    check_authorization
)


import logging
# ... (imports)

async def check_chats_and_reply(page: Page, account: Account):
    """
    Проверка чатов и отправка автоматического ответа на новые сообщения
    ...
    """
    try:
        logging.info(f"[{account.name}] [Auto-Reply] 💬 Проверка чатов...")
        
        # ШАГ 1: ПЕРЕХОД НА СТРАНИЦУ ЧАТОВ
        await page.goto(PLAYEROK_CHAT_URL, timeout=60000)
        await asyncio.sleep(2)
        
        # Проверка авторизации
        if not await check_authorization(page):
            logging.warning(f"[{account.name}] [Auto-Reply] ❌ Сессия истекла!")
            return
        
        logging.info(f"[{account.name}] [Auto-Reply] ✅ Страница чатов загружена. URL: {page.url}")
        
        # ШАГ 2: ПОИСК НЕПРОЧИТАННЫХ ЧАТОВ
        unread_chats = []
        for selector in UNREAD_CHAT_SELECTORS:
            try:
                elements = await page.query_selector_all(selector)
                if elements:
                    unread_chats = elements
                    logging.info(f"[{account.name}] [Auto-Reply] ✅ Найдено {len(unread_chats)} непрочитанных чатов (Селектор: {selector})")
                    break
            except:
                continue
        
        if not unread_chats:
            logging.info(f"[{account.name}] [Auto-Reply] 📭 Новых сообщений нет")
            
            # DEBUG: Dump partial HTML to verify we are on the right page and selectors haven't changed
            # Only dump if we suspect issues (e.g., if we expected chats but found none, though hard to know)
            # For now, let's dump a small snippet if DEBUG mode is on, or just rely on the user report.
            # actually, let's log the first 500 chars to be sure we are not on a login page again?
            # But check_authorization should have caught that.
            
            return
        
        # ШАГ 3: ОТКРЫТИЕ ПЕРВОГО НЕПРОЧИТАННОГО ЧАТА
        logging.info(f"[{account.name}] [Auto-Reply] 🔔 Открываю первый непрочитанный чат...")
        
        try:
            await click_like_human(page, unread_chats[0])
            await asyncio.sleep(3)
            logging.info(f"[{account.name}] [Auto-Reply] ✅ Чат открыт")
        except Exception as e:
            logging.error(f"[{account.name}] [Auto-Reply] ⚠️ Ошибка при открытии чата: {e}")
            return
        
        # ШАГ 4: ПРОВЕРКА, НЕ ОТВЕЧАЛИ ЛИ МЫ УЖЕ
        try:
            last_message_element, _ = await find_element_by_selectors(
                page, 
                OUTGOING_MESSAGE_SELECTORS,
                timeout=2000,
                wait=False
            )
            
            if last_message_element:
                logging.info(f"[{account.name}] [Auto-Reply] ⏭️ Мы уже отвечали в этом чате, пропускаем...")
                return
        except Exception as e:
            logging.warning(f"[{account.name}] [Auto-Reply] ⚠️ Не удалось проверить историю: {e}")
        
        # ШАГ 5: ОТПРАВКА АВТОМАТИЧЕСКОГО ОТВЕТА
        # Ищем поле ввода. find_element_by_selectors вернет (ElementHandle, selector_string)
        input_box, selector_used = await find_element_by_selectors(
            page, 
            MESSAGE_INPUT_SELECTORS,
            timeout=3000
        )
        
        if input_box:
            logging.info(f"[{account.name}] [Auto-Reply] ✍️ Пишем ответ (Селектор: {selector_used})...")
            
            # Фокус и очистка
            await input_box.click()
            
            # Генерируем ответ
            reply_text = "Здравствуйте! Я скоро вам отвечу. (Авто-ответ)"
            
            # Печатаем как человек
            await type_like_human(page, reply_text)
            await asyncio.sleep(0.5)
            
            # Отправляем
            logging.info(f"[{account.name}] [Auto-Reply] 🚀 Отправляем...")
            sent = await send_message(page, SEND_BUTTON_SELECTORS)
            
            if sent:
                logging.info(f"[{account.name}] [Auto-Reply] ✅ Ответ отправлен успешно")
                # Можно добавить задержку перед следующим действием
                await asyncio.sleep(2)
            else:
                logging.error(f"[{account.name}] [Auto-Reply] ❌ Не удалось отправить сообщение")
        else:
            logging.error(f"[{account.name}] [Auto-Reply] ❌ Не найдено поле ввода сообщения")

    except Exception as e:
        logging.error(f"[{account.name}] [Auto-Reply] ❌ Критическая ошибка: {e}")
        import traceback
        logging.error(traceback.format_exc())

        


