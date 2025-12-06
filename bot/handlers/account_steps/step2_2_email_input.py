"""
ШАГ 2.2: Ввод email на странице Playerok
Заполнение формы авторизации
"""
import asyncio
import random
from playwright.async_api import Page


async def fill_email_field(page: Page, email: str):
    """
    Ввод email в форму авторизации с имитацией действий человека
    
    Что делает:
    1. Находит поле email
    2. Кликает на него
    3. Очищает поле
    4. Печатает email посимвольно с задержками
    5. Делает blur (клик в пустое место)
    
    Args:
        page: Страница браузера
        email: Email для ввода
    
    Returns:
        True если успешно, False если ошибка
    """
    print(f"\n{'='*60}")
    print(f"[Step 2.2] ✍️ ВВОД EMAIL")
    print(f"{'='*60}")
    
    # Селектор для поля email
    email_selector = "input[name='email']"
    
    print(f"[Step 2.2] 🔍 Ищу поле email: {email_selector}")
    
    try:
        # Проверяем наличие поля
        email_field = await page.wait_for_selector(email_selector, timeout=10000)
        
        if not email_field:
            print(f"[Step 2.2] ❌ Поле email не найдено!")
            return False
        
        print(f"[Step 2.2] ✅ Поле email найдено!")
        
        # Кликаем на поле
        print(f"[Step 2.2] 🖱️ Кликаю на поле...")
        await page.click(email_selector)
        await asyncio.sleep(0.3)
        
        # Очищаем поле (может быть уже заполнено)
        print(f"[Step 2.2] 🧹 Очищаю поле...")
        await page.press(email_selector, "Control+A")
        await asyncio.sleep(0.1)
        await page.press(email_selector, "Backspace")
        await asyncio.sleep(0.3)
        
        # Печатаем email посимвольно
        print(f"[Step 2.2] ⌨️ Печатаю email: {email}")
        print(f"[Step 2.2]    └─ Посимвольно с задержками (имитация человека)")
        
        char_count = 0
        for char in email:
            await page.keyboard.type(char)
            char_count += 1
            
            # Случайная задержка 50-150 мс
            delay = random.uniform(0.05, 0.15)
            await asyncio.sleep(delay)
            
            # Логируем каждые 5 символов
            if char_count % 5 == 0:
                print(f"[Step 2.2]    └─ Напечатано {char_count}/{len(email)} символов")
        
        print(f"[Step 2.2] ✅ Email введен: {email}")
        
        # Blur - клик в пустое место (имитация потери фокуса)
        print(f"[Step 2.2] 🖱️ Делаю blur (клик в пустое место)...")
        try: 
            await page.click("h2", timeout=1000) 
        except: 
            pass
        
        await asyncio.sleep(1)
        
        print(f"[Step 2.2] ✅ Email успешно заполнен!")
        return True
        
    except Exception as e:
        print(f"\n[Step 2.2] ❌ ОШИБКА при вводе email!")
        print(f"[Step 2.2]    └─ Тип: {type(e).__name__}")
        print(f"[Step 2.2]    └─ Детали: {str(e)}")
        return False
