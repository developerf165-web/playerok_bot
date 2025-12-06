"""
ШАГ 3.2: Получение логина из профиля Playerok
Парсинг имени пользователя после успешной авторизации
"""
import asyncio
from playwright.async_api import Page


async def get_username_from_profile(page: Page):
    """
    Получение логина пользователя из профиля Playerok
    
    Что делает:
    1. Ждет загрузки профиля
    2. Проверяет несколько селекторов для имени
    3. Извлекает логин из URL если селекторы не работают
    
    Args:
        page: Страница браузера
    
    Returns:
        (success: bool, username: str)
    """
    print(f"\n{'='*60}")
    print(f"[Step 3.2] 👤 ПОЛУЧЕНИЕ ЛОГИНА ИЗ ПРОФИЛЯ")
    print(f"{'='*60}")
    
    # Ждем загрузки
    print(f"[Step 3.2] ⏳ Жду загрузки профиля (3 сек)...")
    await asyncio.sleep(3)
    
    current_url = page.url
    print(f"[Step 3.2] 📍 Текущий URL: {current_url}")
    
    # Проверяем, что мы не на странице логина
    if "login" in current_url.lower() or "auth" in current_url.lower():
        print(f"[Step 3.2] ❌ Все еще на странице авторизации!")
        print(f"[Step 3.2]    └─ Возможно неверный код")
        return False, "Неверный код - остались на странице авторизации"
    
    print(f"[Step 3.2] ✅ Успешно вышли со страницы авторизации")
    
    # Возможные селекторы для логина
    username_selectors = [
        "div.profile-username",
        "span.username",
        "h1.profile-name",
        "[data-testid='username']",
        ".user-info .name",
        "div.user-nickname",
        "span.user-login",
        ".header-username",
        "#username"
    ]
    
    print(f"[Step 3.2] 🔍 Ищу логин на странице...")
    print(f"[Step 3.2]    └─ Проверяю {len(username_selectors)} селекторов")
    
    # Пробуем найти логин через селекторы
    for i, selector in enumerate(username_selectors, 1):
        try:
            print(f"[Step 3.2]    └─ [{i}/{len(username_selectors)}] Пробую: {selector}")
            
            element = await page.wait_for_selector(selector, timeout=2000)
            
            if element:
                username = await element.inner_text()
                username = username.strip()
                
                if username and len(username) > 0:
                    print(f"[Step 3.2] ✅ Логин найден через селектор: {selector}")
                    print(f"[Step 3.2] 👤 Логин: {username}")
                    return True, username
                else:
                    print(f"[Step 3.2]       └─ Пустое значение")
                    
        except Exception as e:
            print(f"[Step 3.2]       └─ Не найдено")
            continue
    
    print(f"[Step 3.2] ⚠️ Логин не найден через селекторы")
    
    # Пробуем извлечь из URL
    print(f"[Step 3.2] 🔍 Пробую извлечь логин из URL...")
    
    if "/profile/" in current_url:
        try:
            # URL вида: https://playerok.com/profile/username/...
            parts = current_url.split("/profile/")
            
            if len(parts) > 1:
                username = parts[1].split("/")[0].split("?")[0]
                
                if username and len(username) > 0:
                    print(f"[Step 3.2] ✅ Логин извлечен из URL")
                    print(f"[Step 3.2] 👤 Логин: {username}")
                    return True, username
                    
        except Exception as e:
            print(f"[Step 3.2] ❌ Ошибка при извлечении из URL: {e}")
    
    # Если ничего не помогло
    print(f"[Step 3.2] ❌ Не удалось получить логин!")
    print(f"[Step 3.2]    └─ Используем fallback: 'unknown_user'")
    
    return True, "unknown_user"
