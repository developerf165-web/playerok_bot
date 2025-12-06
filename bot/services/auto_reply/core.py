"""
Логикаи асосии Auto-Reply
Интеграт

сияи ҳамаи компонентҳо
"""
import asyncio
import logging
import json
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.requests import get_accounts
from bot.utils.browser_manager import BrowserManager
from bot.utils.debug_logger import DebugLogger
from bot.services.auto_reply.page_handler import navigate_to_chats, get_chat_list, check_if_chat_has_unread
from bot.services.auto_reply.message_handler import send_message_to_chat
from bot.services.auto_reply.logger import AutoReplyLogger
from bot.utils.security import decrypt_data
from config.settings import AUTO_REPLY_INTERVAL


async def process_account_auto_reply(account, session: AsyncSession):
    """
    Auto-Reply барои як аккаунт
    
    Args:
        account: Модели аккаунт
        session: Сессияи БД
    """
    logger = AutoReplyLogger(account.name)
    
    # Санҷиш: Оё Auto-Reply фаъол аст?
    if not account.auto_reply_enabled:
        logger.debug("Auto-Reply ғайрифаъол")
        return
    
    # Санҷиш: Оё матни ҷавоб ҳаст?
    if not account.welcome_text:
        logger.warning("Матни ҷавоб танзим нашудааст")
        return
    
    logger.info("Оғози Auto-Reply...")
    
    browser_mgr = None
    
    try:
        # 1. Браузер оғоз кардан
        debug_logger = DebugLogger(
            user_id=account.user_id,
            session_name=f"AutoReply_{account.name}"
        )
        
        browser_mgr = BrowserManager(
            user_id=account.user_id,
            debug_logger=debug_logger,
            proxy=None  # TODO: Proxy support
        )
        
        page = await browser_mgr.launch_browser(headless=True)
        logger.success("Браузер оғоз шуд")
        
        # 2. Cookies бор кардан
        logger.debug("Бор кардани cookies...")
        cookies_json = decrypt_data(account.cookie_data)
        cookies = json.loads(cookies_json)
        await page.context.add_cookies(cookies)
        logger.debug(f"Cookies бор шуд: {len(cookies)} шт.")
        
        # 3. Ба саҳифаи чат рафтан
        if not await navigate_to_chats(page, logger):
            logger.error("Ба саҳифаи чат рафта нашуд")
            return
        
        # 4. Рӯйхати чатҳоро гирифтан
        chats = await get_chat_list(page, logger)
        
        if not chats:
            logger.info("Чатҳои нав нестанд")
            return
        
        # 5. Ба ҳар чат ҷавоб фиристодан
        messages_sent = 0
        max_chats = min(5, len(chats))  # Максимум 5 чат
        
        for i, chat in enumerate(chats[:max_chats]):
            logger.info(f"Коркарди чати {i+1}/{max_chats}")
            
            # Санҷиш: Оё чат паёми нав дорад?
            has_unread = await check_if_chat_has_unread(chat, logger)
            
            # Ҷавоб фиристодан
            success = await send_message_to_chat(
                page,
                chat,
                account.welcome_text,
                logger
            )
            
            if success:
                messages_sent += 1
                await asyncio.sleep(3)  # Вақфа байни чатҳо
        
        logger.success(f"Auto-Reply анҷом шуд. Фиристода шуд: {messages_sent} паём")
        
    except Exception as e:
        logger.error(f"Хатогии умумӣ: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Браузер пӯшидан
        if browser_mgr and browser_mgr.browser:
            try:
                await browser_mgr.browser.close()
                logger.debug("Браузер пӯшида шуд")
            except:
                pass


async def start_auto_reply(session: AsyncSession):
    """
    Оғози Auto-Reply барои ҳамаи аккаунтҳо
    
    Ин функсия дар loop кор мекунад ва ҳар AUTO_REPLY_INTERVAL сония
    ҳамаи аккаунтҳоро санҷида, ба чатҳои нав ҷавоб мефиристад.
    
    Args:
        session: Сессияи БД
    """
    logging.info("🤖 Auto-Reply System оғоз шуд")
    
    while True:
        try:
            # Ҳамаи аккаунтҳоро гирифтан
            accounts = await get_accounts(session)
            
            # Барои ҳар аккаунт Auto-Reply иҷро кардан
            for account in accounts:
                if account.is_active and account.auto_reply_enabled:
                    await process_account_auto_reply(account, session)
            
            # Интизор шудан то давраи навбатӣ
            logging.info(f"⏳ Интизор шудан {AUTO_REPLY_INTERVAL} сония...")
            await asyncio.sleep(AUTO_REPLY_INTERVAL)
            
        except Exception as e:
            logging.error(f"❌ Хатогӣ дар Auto-Reply loop: {e}")
            await asyncio.sleep(60)


async def stop_auto_reply():
    """Қатъ кардани Auto-Reply"""
    logging.info("🛑 Auto-Reply System қатъ шуд")
    # TODO: Implement graceful shutdown
