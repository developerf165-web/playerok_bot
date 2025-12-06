"""
ШАГ 3.3: Сохранение cookies и добавление аккаунта в БД
Финальный этап добавления аккаунта
"""
import json
from playwright.async_api import Page
from sqlalchemy.ext.asyncio import AsyncSession
from bot.utils.security import encrypt_data
from bot.database.requests import add_account


async def save_cookies_and_account(
    page: Page,
    session: AsyncSession,
    user_id: int,
    username: str,
    email: str,
    proxy_id: int = None
):
    """
    Сохранение cookies и добавление аккаунта в базу данных
    
    Что делает:
    1. Получает все cookies из браузера
    2. Шифрует cookies
    3. Добавляет аккаунт в БД
    4. Возвращает результат
    
    Args:
        page: Страница браузера
        session: Сессия БД
        user_id: ID пользователя Telegram
        username: Логин на Playerok
        email: Email аккаунта
        proxy_id: ID прокси (если использовался)
    
    Returns:
        (success: bool, message: str)
    """
    print(f"\n{'='*60}")
    print(f"[Step 3.3] 💾 СОХРАНЕНИЕ COOKIES И АККАУНТА")
    print(f"{'='*60}")
    
    try:
        # Получаем cookies
        print(f"[Step 3.3] 🍪 Получаю cookies из браузера...")
        
        context = page.context
        cookies = await context.cookies()
        
        print(f"[Step 3.3] 📊 Количество cookies: {len(cookies)}")
        
        # Показываем основные cookies
        if cookies:
            print(f"[Step 3.3] 📋 Список cookies:")
            for i, cookie in enumerate(cookies[:5], 1):  # Показываем первые 5
                print(f"[Step 3.3]    └─ [{i}] {cookie['name']}: {cookie['value'][:20]}...")
            
            if len(cookies) > 5:
                print(f"[Step 3.3]    └─ ... и еще {len(cookies) - 5} cookies")
        
        # Конвертируем в JSON
        print(f"[Step 3.3] 📦 Конвертирую cookies в JSON...")
        cookies_json = json.dumps(cookies)
        cookies_size = len(cookies_json)
        
        print(f"[Step 3.3] 📏 Размер cookies: {cookies_size} байт ({cookies_size/1024:.2f} KB)")
        
        # Шифруем cookies
        print(f"[Step 3.3] 🔐 Шифрую cookies...")
        encrypted_cookies = encrypt_data(cookies_json)
        encrypted_size = len(encrypted_cookies)
        
        print(f"[Step 3.3] 📏 Размер зашифрованных данных: {encrypted_size} байт ({encrypted_size/1024:.2f} KB)")
        print(f"[Step 3.3] ✅ Cookies зашифрованы!")
        
        # Добавляем аккаунт в БД
        print(f"\n[Step 3.3] 💾 Добавляю аккаунт в базу данных...")
        print(f"[Step 3.3] 📋 Данные аккаунта:")
        print(f"[Step 3.3]    └─ User ID: {user_id}")
        print(f"[Step 3.3]    └─ Username: {username}")
        print(f"[Step 3.3]    └─ Email: {email}")
        print(f"[Step 3.3]    └─ Proxy ID: {proxy_id if proxy_id else 'Нет'}")
        
        await add_account(
            session=session,
            user_id=user_id,
            name=username,
            cookie_data=encrypted_cookies,
            proxy_id=proxy_id
        )
        
        print(f"[Step 3.3] ✅ Аккаунт добавлен в БД!")
        
        # Формируем сообщение об успехе
        success_message = (
            f"✅ <b>Аккаунт успешно добавлен!</b>\n\n"
            f"🔑 Логин: <b>{username}</b>\n"
            f"📧 Email: <code>{email}</code>\n"
            f"🍪 Cookies: {len(cookies)} шт.\n"
        )
        
        if proxy_id:
            success_message += f"🌐 Прокси: Подключен (ID: {proxy_id})\n"
        else:
            success_message += f"⚠️ Прокси: Не используется\n"
        
        success_message += (
            f"\n<b>🟢 Статус:</b> Активен\n"
            f"<b>🤖 Мониторинг:</b> Включен\n\n"
            f"Бот начнет проверять продажи каждые 60 секунд."
        )
        
        print(f"\n[Step 3.3] {'='*60}")
        print(f"[Step 3.3] ✅ СОХРАНЕНИЕ ЗАВЕРШЕНО!")
        print(f"[Step 3.3] {'='*60}")
        
        return True, success_message
        
    except Exception as e:
        print(f"\n[Step 3.3] ❌ ОШИБКА при сохранении!")
        print(f"[Step 3.3]    └─ Тип: {type(e).__name__}")
        print(f"[Step 3.3]    └─ Детали: {str(e)}")
        
        error_message = f"❌ Ошибка при сохранении:\n{str(e)[:100]}"
        
        return False, error_message
