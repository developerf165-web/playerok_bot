"""
ШАГ 2.1: Запуск браузера и переход на страницу авторизации
Часть процесса добавления аккаунта Playerok
"""
import asyncio
from aiogram.types import Message
from bot.utils.debug_logger import DebugLogger
from bot.utils.browser_manager import BrowserManager


async def launch_browser_and_navigate(
    message: Message, 
    user_id: int,
    proxy_string: str = None
):
    """
    Запуск браузера и переход на страницу авторизации Playerok
    
    Что делает:
    1. Создает менеджер браузера
    2. Запускает Chrome (с прокси если есть)
    3. Переходит на playerok.com/profile/auth
    4. Ждет загрузки страницы
    
    Args:
        message: Сообщение от пользователя
        user_id: ID пользователя
        proxy_string: Прокси (ip:port:user:pass) или None
    
    Returns:
        (page, browser_mgr) если успешно
        (None, None) если ошибка
    """
    print(f"\n{'='*60}")
    print(f"[Step 2.1] 🚀 ЗАПУСК БРАУЗЕРА")
    print(f"{'='*60}")
    
    # Создаем логгер для отладки
    debug = DebugLogger(user_id=user_id, session_name="add_account")
    
    # Отправляем уведомление пользователю
    if proxy_string:
        progress_msg = await message.answer("⏳ Запускаю Chrome через прокси...")
        print(f"[Step 2.1] 🌐 Прокси: {proxy_string[:20]}...")
    else:
        progress_msg = await message.answer("⏳ Запускаю Chrome...")
        print(f"[Step 2.1] 📌 Без прокси")
    
    # Создаем менеджер браузера
    print(f"[Step 2.1] 🔧 Создаю менеджер браузера...")
    browser_mgr = BrowserManager(
        user_id=user_id, 
        debug_logger=debug,
        proxy=proxy_string
    )
    
    try:
        # Запуск браузера
        print(f"[Step 2.1] 🌐 Запускаю Chrome...")
        print(f"[Step 2.1]    └─ Headless: False (окно видно)")
        print(f"[Step 2.1]    └─ User ID: {user_id}")
        
        page = await browser_mgr.launch_browser(headless=False)
        
        print(f"[Step 2.1] ✅ Браузер запущен успешно!")
        await progress_msg.edit_text("⏳ Браузер открыт. Перехожу на Playerok...")
        
        # Переход на страницу авторизации
        auth_url = "https://playerok.com/profile/auth"
        print(f"\n[Step 2.1] 🔗 Перехожу на: {auth_url}")
        
        await browser_mgr.navigate_to(auth_url)
        
        print(f"[Step 2.1] ⏳ Жду загрузки страницы (5 сек)...")
        await asyncio.sleep(5)
        
        print(f"[Step 2.1] ✅ Страница загружена!")
        print(f"[Step 2.1] 📍 Текущий URL: {page.url}")
        
        return page, browser_mgr, progress_msg
        
    except Exception as e:
        print(f"\n[Step 2.1] ❌ ОШИБКА при запуске браузера!")
        print(f"[Step 2.1]    └─ Тип: {type(e).__name__}")
        print(f"[Step 2.1]    └─ Детали: {str(e)}")
        
        debug.log_error(e, "launch_browser")
        
        try:
            await progress_msg.edit_text(
                f"❌ Ошибка при запуске браузера:\n{str(e)[:100]}"
            )
        except:
            pass
        
        return None, None, None
