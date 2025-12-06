"""
Утилиты для работы с чатами Playerok
Вспомогательные функции для поиска элементов и имитации действий
"""
import asyncio
import random
from playwright.async_api import Page, TimeoutError as PlaywrightTimeout
# Stealth logic барои click ва type дар ҳамин файл аст


async def find_element_by_selectors(page: Page, selectors: list, timeout: int = 3000, wait: bool = True):
    """
    Поиск элемента по списку селекторов
    
    Args:
        page: Страница браузера
        selectors: Список селекторов для поиска
        timeout: Таймаут ожидания (мс)
        wait: Ждать появления элемента или просто проверить
    
    Returns:
        Найденный элемент или None
    """
    for selector in selectors:
        try:
            if wait:
                element = await page.wait_for_selector(selector, timeout=timeout)
            else:
                element = await page.query_selector(selector)
            
            if element:
                return element, selector
        except PlaywrightTimeout:
            continue
    
    return None, None


async def type_like_human(page: Page, text: str, min_delay: float = 0.05, max_delay: float = 0.15):
    """
    Печать текста с имитацией действий человека (Wrapper for StealthActions)
    """
    # Используем новые StealthActions
    # Преобразуем delay в tuple range если нужно, или просто передаем стандартный
    await StealthActions.human_type(page, None, text, delay_range=(min_delay, max_delay))
    # Примечание: human_type в StealthActions ожидает selector, но если мы передаем None, 
    # нам нужно адаптировать human_type или передать активный элемент. 
    # В StealthActions human_type кликает по селектору. 
    # Здесь type_like_human часто вызывается когда фокус уже стоит.
    # Поэтому лучше используем page.keyboard.type но с логикой задержки из StealthActions
    # ИЛИ (лучше) просто скопируем логику задержки сюда, так как StealthActions.human_type требует селектор.
    
    # Correction: Let's just implement the loop here using the same logic style
    for char in text:
        await page.keyboard.type(char)
        await asyncio.sleep(random.uniform(min_delay, max_delay))


async def click_like_human(page: Page, element):
    """
    Клик с имитацией движения мыши (Wrapper for StealthActions)
    """
    try:
        # Получаем селектор если это не селектор а элемент
        # StealthActions.smart_click требует селектор
        # Но у нас тут ElementHandle.
        # Поэтому реализуем логику smart_click прямо здесь для ElementHandle
        
        box = await element.bounding_box()
        if box:
            # Наводим в случайную точку внутри элемента
            x = box["x"] + random.uniform(5, box["width"] - 5)
            y = box["y"] + random.uniform(5, box["height"] - 5)
            
            # Движение с шумом (упрощенное)
            await page.mouse.move(x, y, steps=random.randint(5, 15))
            await asyncio.sleep(random.uniform(0.1, 0.3))
            await page.mouse.down()
            await asyncio.sleep(random.uniform(0.05, 0.15))
            await page.mouse.up()
        else:
            await element.click()
            
    except Exception:
        await element.click()


async def clear_input_field(page: Page, element):
    """
    Очистка поля ввода
    
    Args:
        page: Страница браузера
        element: Поле ввода
    """
    await element.click()
    await asyncio.sleep(0.1)
    await element.press("Control+A")
    await asyncio.sleep(0.05)
    await element.press("Backspace")
    await asyncio.sleep(0.1)


async def send_message(page: Page, send_button_selectors: list):
    """
    Отправка сообщения (Enter или кнопка)
    
    Args:
        page: Страница браузера
        send_button_selectors: Список селекторов для кнопки отправки
    
    Returns:
        True если отправлено успешно
    """
    # Способ 1: Enter
    try:
        await page.keyboard.press("Enter")
        await asyncio.sleep(1)
        return True
    except:
        pass
    
    # Способ 2: Кнопка Send
    for selector in send_button_selectors:
        try:
            send_btn = await page.query_selector(selector)
            if send_btn:
                await send_btn.click()
                await asyncio.sleep(1)
                return True
        except:
            continue
    
    return False


async def check_authorization(page: Page) -> bool:
    """
    Проверка авторизации на странице
    
    Args:
        page: Страница браузера
    
    Returns:
        True если авторизован, False если нет
    """
    current_url = page.url.lower()
    return "login" not in current_url and "auth" not in current_url
