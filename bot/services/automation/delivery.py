"""
Модуль для автоматической доставки товаров покупателям через чат Playerok
Версия: 2.1 (Рефакторинг - вынесены утилиты)
"""
import asyncio
from playwright.async_api import Page
from bot.utils.playerok_selectors import (
    MESSAGE_INPUT_SELECTORS,
    SEND_BUTTON_SELECTORS,
    OUTGOING_MESSAGE_SELECTORS,
    PLAYEROK_CHAT_URL
)
from bot.utils.chat_helpers import (
    find_element_by_selectors,
    clear_input_field,
    send_message,
    check_authorization
)
from bot.utils.chat_finder import find_buyer_chat


def create_delivery_message(goods_data: str) -> str:
    """
    Создание красивого сообщения для доставки товара
    
    Args:
        goods_data: Данные товара (ключ, код, логин:пароль)
    
    Returns:
        Отформатированное сообщение
    """
    return (
        f"✅ Спасибо за покупку!\n\n"
        f"🎁 Ваш товар:\n"
        f"━━━━━━━━━━━━━━\n"
        f"{goods_data}\n"
        f"━━━━━━━━━━━━━━\n\n"
        f"📝 Инструкция:\n"
        f"Скопируйте данные выше и используйте их для активации.\n\n"
        f"⭐ Если возникнут вопросы - пишите!\n"
        f"Буду благодарен за положительный отзыв 😊"
    )


async def verify_message_sent(page: Page, goods_data: str) -> bool:
    """
    Проверка что сообщение было отправлено
    
    Args:
        page: Страница браузера
        goods_data: Данные товара для проверки
    
    Returns:
        True если сообщение найдено в чате
    """
    try:
        last_message, _ = await find_element_by_selectors(
            page,
            OUTGOING_MESSAGE_SELECTORS,
            timeout=2000,
            wait=False
        )
        
        if last_message:
            text = await last_message.inner_text()
            # Проверяем, что наш текст есть в последнем сообщении
            if goods_data[:20] in text:
                return True
    except:
        pass
    
    return False


import logging
# ... (imports)

async def deliver_goods(page: Page, buyer_name: str, goods_data: str) -> bool:
    """
    Автоматическая доставка товара покупателю через чат
    ...
    """
    try:
        logging.info(f"[Auto-Delivery] 🚚 Начинаю доставку товара для '{buyer_name}'...")
        
        # ШАГ 1: ПЕРЕХОД НА СТРАНИЦУ ЧАТОВ
        await page.goto(PLAYEROK_CHAT_URL, timeout=60000)
        await asyncio.sleep(2)
        
        # Проверка авторизации
        if not await check_authorization(page):
            logging.warning(f"[Auto-Delivery] ❌ Сессия истекла!")
            return False
        
        logging.info(f"[Auto-Delivery] ✅ Страница чатов загружена. URL: {page.url}")
        
        # ШАГ 2: ПОИСК ЧАТА С ПОКУПАТЕЛЕМ
        chat_found = await find_buyer_chat(page, buyer_name)
        
        if not chat_found:
            logging.warning(f"[Auto-Delivery] ❌ Чат с '{buyer_name}' не найден")
            return False
        
        # Ждем открытия чата
        await asyncio.sleep(3)
        
        # ШАГ 3: ПОДГОТОВКА СООБЩЕНИЯ
        message_text = create_delivery_message(goods_data)
        logging.info(f"[Auto-Delivery] 📝 Подготовлено сообщение ({len(message_text)} символов)")
        
        # ШАГ 4: ПОИСК ПОЛЯ ВВОДА
        message_input, selector_used = await find_element_by_selectors(
            page,
            MESSAGE_INPUT_SELECTORS,
            timeout=3000
        )
        
        if not message_input:
            logging.warning(f"[Auto-Delivery] ❌ Не найдено поле ввода сообщения")
            return False
        
        logging.info(f"[Auto-Delivery] ✅ Поле ввода найдено (селектор: {selector_used})")
        
        # ШАГ 5: ОТПРАВКА СООБЩЕНИЯ С ТОВАРОМ
        logging.info(f"[Auto-Delivery] ✍️ Отправляю товар покупателю...")
        
        # Очищаем и вводим текст
        await clear_input_field(page, message_input)
        
        # Для больших сообщений fill() эффективнее чем посимвольный ввод
        await message_input.fill(message_text)
        await asyncio.sleep(0.5)
        
        # Отправка
        send_success = await send_message(page, SEND_BUTTON_SELECTORS)
        
        if not send_success:
            logging.warning(f"[Auto-Delivery] ⚠️ Не удалось нажать кнопку отправки")
            return False
        
        logging.info(f"[Auto-Delivery] ✅ Сообщение отправлено")
        await asyncio.sleep(2)
        
        # ШАГ 6: ПРОВЕРКА ДОСТАВКИ
        message_verified = await verify_message_sent(page, goods_data)
        
        if message_verified:
            logging.info(f"[Auto-Delivery] 🎉 Товар успешно доставлен покупателю '{buyer_name}'!")
            return True
        else:
            logging.warning(f"[Auto-Delivery] ⚠️ Подтверждение доставки не получено (но сообщение отправлено)")
            return True  # Все равно возвращаем True, т.к. отправка была
        
    except Exception as e:
        logging.error(f"[Auto-Delivery] ❌ Критическая ошибка: {e}")
        import traceback
        logging.error(traceback.format_exc())
        return False

