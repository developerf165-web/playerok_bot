"""
Функции для работы с прокси
Важно для защиты от блокировок на сервере
"""
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.models import Proxy


async def add_proxy(session: AsyncSession, ip_port: str, auth: str = None, user_id: int = None):
    """
    Добавление прокси
    
    Args:
        ip_port: IP:Port прокси
        auth: Авторизация (user:pass) или None
        user_id: ID пользователя (для фильтрации на сервере)
    """
    new_proxy = Proxy(
        ip_port=ip_port,
        auth=auth,
        is_active=True
    )
    session.add(new_proxy)
    await session.commit()
    return new_proxy


async def get_proxies(session: AsyncSession, is_active: bool = None, user_id: int = None):
    """
    Получение списка прокси
    
    Args:
        is_active: Фильтр по активности
        user_id: Фильтр по пользователю (через аккаунты) - важно для сервера!
                 Если указан, возвращает прокси, используемые аккаунтами пользователя
    """
    from bot.database.models import Account
    
    query = select(Proxy)
    
    # Если указан user_id, фильтруем через аккаунты пользователя
    if user_id:
        # Получаем прокси, которые используются аккаунтами пользователя
        user_accounts = await session.execute(
            select(Account).where(Account.user_id == user_id)
        )
        account_list = user_accounts.scalars().all()
        proxy_ids = [acc.proxy_id for acc in account_list if acc.proxy_id]
        
        if proxy_ids:
            # Возвращаем только прокси, используемые аккаунтами пользователя
            query = query.where(Proxy.id.in_(proxy_ids))
        else:
            # Если у пользователя нет аккаунтов с прокси, возвращаем пустой список
            return []
    
    if is_active is not None:
        query = query.where(Proxy.is_active == is_active)
    
    result = await session.execute(query)
    return result.scalars().all()


async def delete_proxy(session: AsyncSession, proxy_id: int):
    """Удаление прокси"""
    await session.execute(delete(Proxy).where(Proxy.id == proxy_id))
    await session.commit()

