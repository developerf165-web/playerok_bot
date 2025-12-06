"""
ШАГ 3.1: Ввод кода верификации на странице
Заполнение поля с кодом
"""
import asyncio
import random
from playwright.async_api import Page


async def enter_verification_code(page: Page, code: str, browser_mgr=None):
    """
    Ввод кода верификации с имитацией действий человека
    
    Что делает:
    1. Ищет поле для кода
    2. Кликает на поле
    3. Очищает поле
    4. Вводит код посимвольно
    5. Нажимает Enter или кнопку подтверждения
    
    Args:
        page: Страница браузера
        code: Код верификации (например: "123456")
        browser_mgr: Менеджер браузера для логов (опционально)
    
    Returns:
        (success: bool, error: str)
    """
    from bot.utils.stealth import human_type
    from bot.utils.logging_helper import SafeLogger
    from pathlib import Path
    import re
    import asyncio
    import random
    
    # Логгер
    logger = SafeLogger(browser_mgr)
    
    logger.log(f"🔐 ВВОД КОДА ВЕРИФИКАЦИИ (Code: {code})")
    
    # 🆕 Сохраняем HTML для дебага
    try:
        html_content = await page.content()
        debug_dir = Path("bot/logs/html_debug")
        debug_dir.mkdir(parents=True, exist_ok=True)
        
        # Сохраняем полный HTML
        with open(debug_dir / "step3_full_page.html", "w", encoding="utf-8") as f:
            f.write(html_content)
        
        # Извлекаем только формы и инпуты для быстрого просмотра
        inputs = re.findall(r'<input[^>]*>', html_content, re.IGNORECASE)
        forms = re.findall(r'<form[^>]*>.*?</form>', html_content, re.IGNORECASE | re.DOTALL)
        
        with open(debug_dir / "step3_inputs_only.html", "w", encoding="utf-8") as f:
            f.write("<!-- Все INPUT элементы на странице -->\n")
            for inp in inputs:
                f.write(inp + "\n")
        
        with open(debug_dir / "step3_forms_only.html", "w", encoding="utf-8") as f:
            f.write("<!-- Все FORM элементы на странице -->\n")
            for form in forms:
                f.write(form + "\n\n")
        
        logger.log(f"📁 HTML сохранен в: {debug_dir.absolute()}")
    except Exception as e:
        logger.log(f"⚠️ Не удалось сохранить HTML: {e}", level="warning")
    
    # Возможные селекторы для полей кода (6 отдельных полей!)
    code_selectors = [
        "input[type='number'][inputmode='numeric']",  # Основной селектор
        "input[data-id]",  # По атрибуту data-id
        "input[type='number'][maxlength='6']",
        "input[type='number'][max='9']",
        "input[name='code']",  # Старый вариант на случай изменений
        "input[type='text']",
    ]
    
    logger.log(f"🔍 Ищу поля для кода ({len(code_selectors)} селекторов)...")
    
    code_fields = []
    
    # Пробуем найти ВСЕ поля (должно быть 6)
    for selector in code_selectors:
        try:
            elements = await page.query_selector_all(selector)
            if len(elements) >= 6:  # Должно быть минимум 6 полей
                code_fields = elements[:6]  # Берем первые 6
                logger.log(f"✅ Найдено {len(code_fields)} полей: {selector}")
                break
        except:
            continue
    
    if not code_fields or len(code_fields) < 6:
        logger.log(f"❌ Поля для кода не найдены (найдено: {len(code_fields)})!", level="error")
        return False, f"Поле для кода не найдено (найдено {len(code_fields)} из 6)"
    
    
    try:
        # Вводим код посимвольно в каждое поле
        logger.log(f"✍️ Ввожу код по цифрам (6 полей)...")
        
        # Код должен быть 6 цифр
        if len(code) != 6:
            return False, f"Код должен быть 6 цифр, получено: {len(code)}"
        
        for i, digit in enumerate(code):
            field = code_fields[i]
            
            # Кликаем на поле
            await field.click()
            await asyncio.sleep(0.1)
            
            # Очищаем (на случай если там что-то есть)
            await field.press("Control+A")
            await field.press("Backspace")
            
            # Вводим цифру
            await field.type(digit)
            await asyncio.sleep(random.uniform(0.1, 0.2))
            
            logger.log(f"  [{i+1}/6] Введено: {digit}")
        
        logger.log(f"✅ Код введен полностью!")
        
        # Нажимаем Enter
        await page.keyboard.press("Enter")
        
        # Ждем реакции сайта
        await asyncio.sleep(2)
        
        return True, "Код введен"

    except Exception as e:
        if browser_mgr: browser_mgr.debug.log_error(e, "enter_code")
        return False, f"Ошибка ввода: {str(e)}"
        
        # Ждем немного
        await asyncio.sleep(0.5)
        
        # Пробуем нажать Enter
        print(f"[Step 3.1] ⏎ Нажимаю Enter...")
        await page.keyboard.press("Enter")
        
        print(f"[Step 3.1] ⏳ Жду ответа сервера (3 сек)...")
        await asyncio.sleep(3)
        
        print(f"[Step 3.1] ✅ Код отправлен!")
        return True, None
        
    except Exception as e:
        print(f"\n[Step 3.1] ❌ ОШИБКА при вводе кода!")
        print(f"[Step 3.1]    └─ Тип: {type(e).__name__}")
        print(f"[Step 3.1]    └─ Детали: {str(e)}")
        return False, str(e)
