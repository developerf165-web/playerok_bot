"""
Автоматический выбор прокси для аккаунта
Работает только если REQUIRE_PROXY = True в config.py
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from bot.database.requests import get_proxies
from bot.database.models import Account
from config import REQUIRE_PROXY


async def check_proxy_required() -> bool:
    """
    Проверка, нужен ли прокси для работы
    
    Returns:
        True если прокси обязателен, False если можно без прокси
    """
    return REQUIRE_PROXY


async def get_user_proxy(session: AsyncSession, user_id: int):
    """
    Получение прокси пользователя
    
    Args:
        session: Сессия БД
        user_id: ID пользователя Telegram
        
    Returns:
        Объект Proxy или None
        
    Логика:
    1. Если REQUIRE_PROXY = False → возвращает None (прокси не нужен)
    2. Если REQUIRE_PROXY = True → ищет доступный прокси пользователя
    """
    # Если прокси не требуется - возвращаем None
    if not REQUIRE_PROXY:
        return None
    
    # Получаем все активные прокси
    proxies = await get_proxies(session, is_active=True)
    
    if not proxies:
        return None  # Нет доступных прокси
    
    # Ищем прокси, который еще не используется другими аккаунтами пользователя
    for proxy in proxies:
        result = await session.execute(
            select(Account).where(
                Account.user_id == user_id,
                Account.proxy_id == proxy.id
            )
        )
        existing_account = result.scalar_one_or_none()
        
        # Если этот прокси не используется - возвращаем его
        if not existing_account:
            return proxy
    
    # Если все прокси заняты - берем первый доступный
    return proxies[0] if proxies else None


async def assign_proxy_to_account(session: AsyncSession, account_id: int, proxy_id: int):
    """
    Привязка прокси к аккаунту
    
    Args:
        session: Сессия БД
        account_id: ID аккаунта
        proxy_id: ID прокси
        
    Returns:
        True если успешно, False если аккаунт не найден
    """
    result = await session.execute(
        select(Account).where(Account.id == account_id)
    )
    account = result.scalar_one_or_none()
    
    if account:
        account.proxy_id = proxy_id
        await session.commit()
        return True
    
    return False


def format_proxy_for_browser(proxy_data: str) -> dict:
    """
    Форматирование строки прокси для браузера
    
    Args:
        proxy_data: Строка вида "ip:port:user:pass" или "ip:port"
        
    Returns:
        Словарь с данными прокси для Playwright
        
    Примеры:
        "192.168.1.1:8080" → {"server": "192.168.1.1:8080"}
        "192.168.1.1:8080:user:pass" → {"server": "192.168.1.1:8080", "username": "user", "password": "pass"}
    """
    parts = proxy_data.split(":")
    
    if len(parts) < 2:
        return None
    
    result = {
        "server": f"{parts[0]}:{parts[1]}"
    }
    
    # Если есть авторизация
    if len(parts) >= 4:
        result["username"] = parts[2]
        result["password"] = parts[3]
    
    return result
