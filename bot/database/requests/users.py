"""
Функции для работы с пользователями в базе данных
Важно для многопользовательского режима на сервере
"""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.models import User


async def add_user(session: AsyncSession, telegram_id: int, username: str = None):
    """Добавление пользователя"""
    new_user = User(telegram_id=telegram_id, username=username)
    session.add(new_user)
    await session.commit()
    return new_user


async def get_user(session: AsyncSession, telegram_id: int):
    """Получение данных пользователя"""
    result = await session.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    return result.scalar_one_or_none()



