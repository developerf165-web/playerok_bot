"""
ШАГ 2.3: Нажатие кнопки отправки кода
Отправка формы авторизации
"""
import asyncio
from playwright.async_api import Page


async def click_submit_button(page: Page):
    """
    Нажатие кнопки отправки кода с имитацией действий человека
    
    Что делает:
    1. Находит кнопку submit
    2. Получает координаты кнопки
    3. Плавно двигает мышь к кнопке
    4. Делает клик с задержками (down/up)
    5. Ждет исчезновения кнопки
    
    Args:
        page: Страница браузера
    
    Returns:
        True если успешно, False если ошибка
    """
    print(f"\n{'='*60}")
    print(f"[Step 2.3] 🖱️ НАЖАТИЕ КНОПКИ ОТПРАВКИ")
    print(f"{'='*60}")
    
    # Селектор кнопки
    submit_btn_selector = "button[type='submit']"
    
    print(f"[Step 2.3] 🔍 Ищу кнопку: {submit_btn_selector}")
    
    try:
        # Находим кнопку
        submit_btn = page.locator(submit_btn_selector)
        
        # Проверяем видимость
        is_visible = await submit_btn.is_visible()
        print(f"[Step 2.3] 📍 Кнопка видна: {is_visible}")
        
        if not is_visible:
            print(f"[Step 2.3] ❌ Кнопка не видна!")
            return False
        
        print(f"[Step 2.3] ✅ Кнопка найдена!")
        
        # Получаем координаты кнопки
        print(f"[Step 2.3] 📐 Получаю координаты кнопки...")
        btn_box = await submit_btn.bounding_box()
        
        if btn_box:
            # Вычисляем центр кнопки
            center_x = btn_box["x"] + btn_box["width"] / 2
            center_y = btn_box["y"] + btn_box["height"] / 2
            
            print(f"[Step 2.3] 📍 Координаты кнопки:")
            print(f"[Step 2.3]    └─ X: {center_x:.2f}")
            print(f"[Step 2.3]    └─ Y: {center_y:.2f}")
            print(f"[Step 2.3]    └─ Ширина: {btn_box['width']:.2f}")
            print(f"[Step 2.3]    └─ Высота: {btn_box['height']:.2f}")
            
            # Плавное движение мыши к кнопке
            print(f"[Step 2.3] 🖱️ Двигаю мышь к кнопке (15 шагов)...")
            await page.mouse.move(center_x, center_y, steps=15)
            
            print(f"[Step 2.3] ⏳ Задержка 0.3 сек...")
            await asyncio.sleep(0.3)
            
            # Нажатие мыши (down -> up с задержкой)
            print(f"[Step 2.3] 🖱️ Нажимаю левую кнопку мыши...")
            await page.mouse.down()
            
            print(f"[Step 2.3] ⏳ Задержка 0.1 сек (удержание)...")
            await asyncio.sleep(0.1)
            
            print(f"[Step 2.3] 🖱️ Отпускаю левую кнопку мыши...")
            await page.mouse.up()
            
        else:
            # Если не получилось получить координаты - обычный клик
            print(f"[Step 2.3] ⚠️ Не удалось получить координаты, использую обычный клик")
            await submit_btn.click()
        
        print(f"[Step 2.3] ✅ Клик выполнен!")
        
        # Ждем реакции страницы
        print(f"[Step 2.3] ⏳ Жду реакции страницы (3 сек)...")
        await asyncio.sleep(3)
        
        # Проверяем, исчезла ли кнопка (значит форма отправлена)
        is_still_visible = await submit_btn.is_visible()
        
        if not is_still_visible:
            print(f"[Step 2.3] ✅ Кнопка исчезла - форма отправлена!")
        else:
            print(f"[Step 2.3] ⚠️ Кнопка еще видна - возможно форма не отправлена")
        
        print(f"[Step 2.3] ✅ Отправка завершена!")
        return True
        
    except Exception as e:
        print(f"\n[Step 2.3] ❌ ОШИБКА при нажатии кнопки!")
        print(f"[Step 2.3]    └─ Тип: {type(e).__name__}")
        print(f"[Step 2.3]    └─ Детали: {str(e)}")
        return False
