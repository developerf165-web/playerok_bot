"""
ПАРСЕР ЗАКАЗОВ 2: Парсинг элементов заказов со страницы
Извлечение данных о продажах
"""
from playwright.async_api import Page


import logging

async def parse_orders_from_page(page: Page, account_name: str):
    """
    Парсинг заказов со страницы истории
    ...
    """
    logging.info(f"[{account_name}] [Orders Parser 2] 📦 ПАРСИНГ ЗАКАЗОВ")
    
    # ... (existing logic) ...
    
    # Возможные селекторы для заказов
    order_selectors = [
        ".history-item",
        ".order-item",
        "[data-order-id]",
        ".sale-item",
        ".transaction-item"
    ]
    
    items = []
    
    # Пробуем каждый селектор
    for i, selector in enumerate(order_selectors, 1):
        try:
            elements = await page.query_selector_all(selector)
            
            if elements and len(elements) > 0:
                items = elements
                logging.info(f"[{account_name}] [Orders Parser 2] ✅ Найдено элементов: {len(items)} (Селектор: {selector})")
                break
                
        except Exception as e:
            continue
    
    if not items:
        logging.warning(f"[{account_name}] [Orders Parser 2] 📭 Заказы не найдены. Список пуст или селектор неверный.")
        
        # LOGGING FOR DEBUGGING
        try:
            content = await page.content()
            logging.debug(f"[{account_name}] [Orders Parser 2] 🐛 HTML DUMP (first 1000 chars):\n{content[:1000]}...")
        except:
            logging.error(f"[{account_name}] [Orders Parser 2] ⚠️ Could not dump HTML")
            
        return []
    
    logging.info(f"[{account_name}] [Orders Parser 2] 📊 Парсю данные заказов...")
    
    orders_data = []
    
    for idx, item in enumerate(items, 1):
        try:
            # Парсинг ID заказа
            order_id = "Unknown"
            try:
                id_el = await item.query_selector(".id, .order-id, [data-id]")
                if id_el:
                    order_id = await id_el.inner_text()
                    order_id = order_id.strip()
            except:
                pass
            
            # Парсинг названия товара
            title = "Товар"
            try:
                title_el = await item.query_selector(".title, .product-name, .item-title")
                if title_el:
                    title = await title_el.inner_text()
                    title = title.strip()
            except:
                pass
            
            # Парсинг цены
            price = "0"
            try:
                price_el = await item.query_selector(".price, .amount, .cost")
                if price_el:
                    price = await price_el.inner_text()
                    price = price.strip()
            except:
                pass
            
            # Парсинг покупателя
            buyer = "Аноним"
            try:
                buyer_el = await item.query_selector(".user, .buyer, .customer")
                if buyer_el:
                    buyer = await buyer_el.inner_text()
                    buyer = buyer.strip()
            except:
                pass
            
            logging.info(f"[{account_name}] [Orders Parser 2] 📦 Заказ #{idx}: ID={order_id}, Товар={title}, Цена={price}, Покупатель={buyer}")
            
            # Добавляем в список
            orders_data.append({
                'order_id': order_id,
                'title': title,
                'price': price,
                'buyer': buyer
            })
            
        except Exception as e:
            logging.error(f"[{account_name}] [Orders Parser 2] ❌ Ошибка парсинга заказа #{idx}: {e}")
            continue
    
    logging.info(f"[{account_name}] [Orders Parser 2] ✅ ПАРСИНГ ЗАВЕРШЕН. Обработано: {len(orders_data)}")
    
    return orders_data
