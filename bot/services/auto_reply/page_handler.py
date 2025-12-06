"""
Кор бо саҳифаи чат
Навигатсия ва гирифтани рӯйхати чатҳо
"""
import asyncio
from playwright.async_api import Page
from bot.services.auto_reply.logger import AutoReplyLogger


async def navigate_to_chats(page: Page, logger: AutoReplyLogger) -> bool:
    """
    Ба саҳифаи чат рафтан
    
    Args:
        page: Саҳифаи Playwright
        logger: Логгер
        
    Returns:
        bool: True агар муваффақ
    """
    try:
        logger.info("Рафтан ба /chats...")
        await page.goto(
            "https://playerok.com/chats",
            wait_until="domcontentloaded",
            timeout=15000
        )
        
        # Интизор шудан то саҳифа бор шавад
        logger.debug("Интизор шудан то саҳифа бор шавад...")
        await asyncio.sleep(3)
        
        logger.success("Саҳифа бор шуд")
        return True
        
    except Exception as e:
        logger.error(f"Хатогӣ дар бор кардани саҳифа: {e}")
        return False


async def get_chat_list(page: Page, logger: AutoReplyLogger) -> list:
    """
    Рӯйхати чатҳоро гирифтан
    
    Args:
        page: Саҳифаи Playwright
        logger: Логгер
        
    Returns:
        list: Рӯйхати элементҳои чат
    """
    try:
        logger.debug("Ҷустуҷӯи чатҳо...")
        
        # Кӯшиши якчанд селектор барои чатҳо
        selectors = [
            "[class*='chat']",
            "[class*='conversation']",
            "[class*='ChatItem']",
            "[data-testid*='chat']"
        ]
        
        chats = []
        for selector in selectors:
            try:
                # Интизор шудан то элемент пайдо шавад
                await page.wait_for_selector(
                    selector,
                    state="visible",
                    timeout=5000
                )
                
                # Ҳамаи чатҳоро гирифтан
                chats = await page.query_selector_all(selector)
                
                if chats:
                    logger.debug(f"Чатҳо ёфт шуданд бо селектор: {selector}")
                    break
                    
            except:
                continue
        
        if not chats:
            logger.warning("Чатҳо бо ҳеҷ селектор ёфт нашуданд")
            return []
        
        logger.info(f"Ёфт шуд {len(chats)} чат")
        return chats
        
    except Exception as e:
        logger.warning(f"Хатогӣ дар ҷустуҷӯи чатҳо: {e}")
        return []


async def check_if_chat_has_unread(chat_element, logger: AutoReplyLogger) -> bool:
    """
    Санҷиш: Оё чат паёми нав дорад?
    
    Args:
        chat_element: Элементи чат
        logger: Логгер
        
    Returns:
        bool: True агар паёми нав дорад
    """
    try:
        # Ҷустуҷӯи нишонаҳои паёми нав
        unread_indicators = [
            "[class*='unread']",
            "[class*='badge']",
            "[class*='notification']",
            ".MuiBadge-badge"
        ]
        
        for selector in unread_indicators:
            indicator = await chat_element.query_selector(selector)
            if indicator:
                is_visible = await indicator.is_visible()
                if is_visible:
                    logger.debug("Паёми нав ёфт шуд")
                    return True
        
        return False
        
    except Exception as e:
        logger.debug(f"Хатогӣ дар санҷиши unread: {e}")
        return False
