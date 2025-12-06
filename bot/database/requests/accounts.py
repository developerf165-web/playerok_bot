"""
Функции для работы с аккаунтами Playerok
Включает шифрование cookies для безопасности
"""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.models import Account
from bot.utils.encryption import encrypt_data


async def add_account(session: AsyncSession, user_id: int, name: str, cookie_data: str, proxy_id: int = None):
    """
    Добавление нового аккаунта
    
    Args:
        user_id: ID пользователя Telegram
        name: Название аккаунта (логин с сайта)
        cookie_data: JSON с cookies (уже зашифрован)
        proxy_id: ID прокси (опционально)
    """
    # cookie_data уже зашифрован в step3_3, не шифруем повторно!
    
    new_account = Account(
        user_id=user_id,
        name=name,
        cookie_data=cookie_data,
        proxy_id=proxy_id,
        is_active=True
    )
    session.add(new_account)
    await session.commit()
    return new_account


async def get_accounts(session: AsyncSession, user_id: int = None):
    """Получение списка аккаунтов"""
    query = select(Account)
    if user_id:
        query = query.where(Account.user_id == user_id)
    
    result = await session.execute(query)
    return result.scalars().all()


async def get_account_by_id(session: AsyncSession, account_id: int):
    """Получение аккаунта по ID"""
    result = await session.execute(
        select(Account).where(Account.id == account_id)
    )
    return result.scalar_one_or_none()


async def update_account_status(session: AsyncSession, account_id: int, is_active: bool):
    """Изменение статуса аккаунта"""
    account = await get_account_by_id(session, account_id)
    if account:
        account.is_active = is_active
        await session.commit()


async def update_account_settings(session: AsyncSession, account_id: int, auto_reply: bool = None, text: str = None):
    """Обновление настроек аккаунта"""
    account = await session.get(Account, account_id)
    if account:
        if auto_reply is not None:
            account.auto_reply_enabled = auto_reply
        if text is not None:
            account.welcome_text = text
        await session.commit()


async def update_account_auto_reply(session: AsyncSession, account_id: int, enabled: bool):
    """
    Иваз кардани статуси Auto-Reply
    
    Args:
        session: Сессияи БД
        account_id: ID аккаунт
        enabled: True = фаъол, False = ғайрифаъол
    """
    account = await get_account_by_id(session, account_id)
    if account:
        account.auto_reply_enabled = enabled
        await session.commit()


async def update_account_welcome_text(session: AsyncSession, account_id: int, welcome_text: str):
    """
    Иваз кардани матни ҷавоб
    
    Args:
        session: Сессияи БД
        account_id: ID аккаунт
        welcome_text: Матни нав
    """
    account = await get_account_by_id(session, account_id)
    if account:
        account.welcome_text = welcome_text
        await session.commit()


