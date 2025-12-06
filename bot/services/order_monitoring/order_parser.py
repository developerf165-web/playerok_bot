"""
Парсинги фурӯшҳо аз Playerok
Гирифтан ва таҳлили маълумоти фурӯшҳо
"""
import asyncio
from playwright.async_api import Page
from bot.services.order_monitoring.logger import OrderLogger
from bot.services.order_monitoring.selectors import *


async def get_orders_list(page: Page, logger: OrderLogger) -> list:
    """
    Гирифтани рӯйхати фурӯшҳо
    БО ДАСТГИРИИ СКРОЛЛ
    
    Args:
        page: Саҳифаи Playwright
        logger: Логгер
        
    Returns:
        list: Рӯйхати фурӯшҳо
    """
    try:
        logger.debug("Рафтан ба саҳифаи фурӯшҳо...")
        
        await page.goto(ORDERS_URL, wait_until="domcontentloaded", timeout=15000)
        await asyncio.sleep(3)
        
        logger.debug("Ҷустуҷӯи элементҳои фурӯш...")
        
        # Скролл барои бор кардани фурӯшҳои бештар
        previous_count = 0
        max_scrolls = 5  # Максимум 5 маротиба (фурӯшҳо одатан кам ҳастанд)
        
        for i in range(max_scrolls):
            order_elements = await page.query_selector_all(ORDER_ITEM_SELECTOR)
            current_count = len(order_elements)
            
            logger.debug(f"Скролл {i+1}: {current_count} фурӯш")
            
            if current_count == previous_count and current_count > 0:
                logger.debug("Ҳамаи фурӯшҳо бор шуданд")
                break
            
            previous_count = current_count
            
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await asyncio.sleep(2)
        
        # Гирифтани ҳамаи фурӯшҳо
        order_elements = await page.query_selector_all(ORDER_ITEM_SELECTOR)
        
        if not order_elements:
            logger.debug("Элементҳои фурӯш ёфт нашуданд")
            return []
        
        logger.info(f"Ҳамагӣ ёфт шуд: {len(order_elements)} фурӯш")
        
        orders = []
        for elem in order_elements:  # Ҳамаи фурӯшҳо
            order_data = await parse_order_element(elem, logger)
            if order_data:
                orders.append(order_data)
        
        logger.info(f"Парс шуд {len(orders)} фурӯш")
        return orders
        
    except Exception as e:
        logger.error(f"Хатогӣ дар гирифтани фурӯшҳо: {e}")
        return []


async def parse_order_element(element, logger: OrderLogger) -> dict:
    """
    Парсинги як элементи фурӯш
    
    Args:
        element: Элементи фурӯш
        logger: Логгер
        
    Returns:
        dict: Маълумоти фурӯш ё None
    """
    try:
        # Гирифтани ID фурӯш
        order_id = await element.get_attribute("data-order-id")
        if not order_id:
            # Кӯшиши дигар
            id_elem = await element.query_selector(ORDER_ID_SELECTOR)
            if id_elem:
                order_id = await id_elem.inner_text()
        
        if not order_id:
            logger.debug("Order ID ёфт нашуд")
            return None
        
        # Гирифтани номи харидор
        buyer_elem = await element.query_selector(BUYER_NAME_SELECTOR)
        buyer = await buyer_elem.inner_text() if buyer_elem else "Unknown"
        
        # Гирифтани номи маҳсулот
        product_elem = await element.query_selector(PRODUCT_NAME_SELECTOR)
        product = await product_elem.inner_text() if product_elem else "Unknown"
        
        # Гирифтани маблағ
        amount_elem = await element.query_selector(AMOUNT_SELECTOR)
        amount = await amount_elem.inner_text() if amount_elem else "0"
        
        # Гирифтани статус
        status_elem = await element.query_selector(STATUS_SELECTOR)
        status = await status_elem.inner_text() if status_elem else "Unknown"
        
        return {
            "order_id": str(order_id).strip(),
            "buyer": buyer.strip(),
            "product": product.strip(),
            "amount": amount.strip(),
            "status": status.strip(),
            "url": f"https://playerok.com/orders/{order_id}"
        }
        
    except Exception as e:
        logger.debug(f"Хатогӣ дар парсинги элемент: {e}")
        return None
