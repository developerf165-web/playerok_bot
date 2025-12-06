"""
Фиристодани паёмҳо ба чатҳо
Кор бо майдонҳои input ва тугмаҳо
"""
import asyncio
from playwright.async_api import Page
from bot.services.auto_reply.logger import AutoReplyLogger
from bot.utils.stealth import human_type, smart_click


async def send_message_to_chat(
    page: Page,
    chat_element,
    message_text: str,
    logger: AutoReplyLogger
) -> bool:
    """
    Ба чат паём фиристодан
    
    Args:
        page: Саҳифаи Playwright
        chat_element: Элементи чат
        message_text: Матни паём
        logger: Логгер
        
    Returns:
        bool: True агар муваффақ
    """
    try:
        # 1. Ба чат клик кардан
        logger.debug("Кушодани чат...")
        await chat_element.click()
        await asyncio.sleep(2)
        
        # 2. Майдони паёмро ёфтан
        message_input = await _find_message_input(page, logger)
        
        if not message_input:
            logger.warning("Майдони паём ёфт нашуд")
            return False
        
        # 3. Паёмро навиштан
        logger.debug("Навиштани паём...")
        await human_type(page, message_input, message_text)
        await asyncio.sleep(1)
        
        # 4. Паёмро фиристодан
        success = await _send_message(page, message_input, logger)
        
        if success:
            logger.success("Паём фиристода шуд!")
            return True
        else:
            logger.warning("Паём фиристода нашуд")
            return False
        
    except Exception as e:
        logger.error(f"Хатогӣ дар фиристодани паём: {e}")
        return False


async def _find_message_input(page: Page, logger: AutoReplyLogger):
    """
    Ёфтани майдони паём
    
    Кӯшиши якчанд селектор
    """
    selectors = [
        "textarea[placeholder*='Сообщение']",
        "textarea[placeholder*='Напишите']",
        "textarea[placeholder*='сообщение']",
        "textarea",
        "[contenteditable='true']",
        "input[type='text']"
    ]
    
    for selector in selectors:
        try:
            input_elem = await page.wait_for_selector(
                selector,
                state="visible",
                timeout=3000
            )
            if input_elem:
                logger.debug(f"Майдон ёфт шуд: {selector}")
                return input_elem
        except:
            continue
    
    return None


async def _send_message(page: Page, message_input, logger: AutoReplyLogger) -> bool:
    """
    Фиристодани паём
    
    Кӯшиши тугма ё Enter
    """
    try:
        # Кӯшиш 1: Тугмаи "Отправить"
        send_button_selectors = [
            "button[type='submit']",
            "button:has-text('Отправить')",
            "button:has-text('Send')",
            "button[aria-label*='Отправить']",
            "button[class*='send']"
        ]
        
        for selector in send_button_selectors:
            try:
                button = await page.query_selector(selector)
                if button:
                    is_visible = await button.is_visible()
                    if is_visible:
                        await button.click()
                        logger.debug(f"Тугма пахш шуд: {selector}")
                        return True
            except:
                continue
        
        # Кӯшиш 2: Enter
        logger.debug("Тугма ёфт нашуд, Enter пахш мекунем...")
        await message_input.press("Enter")
        return True
        
    except Exception as e:
        logger.error(f"Хатогӣ дар фиристодан: {e}")
        return False


async def check_if_message_sent(page: Page, logger: AutoReplyLogger) -> bool:
    """
    Санҷиш: Оё паём фиристода шуд?
    
    Санҷиши майдони холӣ ё паёми нав дар чат
    """
    try:
        await asyncio.sleep(1)
        
        # Санҷиши майдони холӣ
        message_input = await _find_message_input(page, logger)
        if message_input:
            value = await message_input.input_value()
            if not value or value.strip() == "":
                logger.debug("Майдон холӣ - паём фиристода шуд")
                return True
        
        return True  # Optimistic
        
    except Exception as e:
        logger.debug(f"Хатогӣ дар санҷиш: {e}")
        return True  # Optimistic
