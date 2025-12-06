"""
Функции для работы с заказами
Важно для отслеживания продаж на сервере
"""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.models import Order, Account


async def add_order(session: AsyncSession, account_id: int, order_id_site: str, 
                   title: str, price: str, buyer_name: str):
    """Добавление заказа"""
    new_order = Order(
        account_id=account_id,
        order_id_site=order_id_site,
        title=title,
        price=price,
        buyer_name=buyer_name,
        status="new"
    )
    session.add(new_order)
    await session.commit()
    return new_order


async def get_orders(session: AsyncSession, account_id: int = None, status: str = None, user_id: int = None):
    """
    Получение списка заказов
    
    Args:
        account_id: Фильтр по аккаунту
        status: Фильтр по статусу (new, delivered, completed)
        user_id: Фильтр по пользователю (через аккаунты) - важно для сервера!
    """
    query = select(Order)
    
    # Если указан user_id, фильтруем через аккаунты (критично для сервера!)
    if user_id:
        query = query.join(Account).where(Account.user_id == user_id)
    elif account_id:
        query = query.where(Order.account_id == account_id)
    
    if status:
        query = query.where(Order.status == status)
    
    # Сортируем по дате создания (новые сверху)
    query = query.order_by(Order.created_at.desc())
    
    result = await session.execute(query)
    return result.scalars().all()


async def update_order_status(session: AsyncSession, order_id: int, status: str):
    """Обновление статуса заказа"""
    result = await session.execute(
        select(Order).where(Order.id == order_id)
    )
    order = result.scalar_one_or_none()
    
    if order:
        order.status = status
        await session.commit()
        return order
    return None


async def order_exists(session: AsyncSession, order_id_site: str) -> bool:
    """
    Санҷиш: Оё фурӯш дар БД ҳаст?
    
    Args:
        session: Сессияи БД
        order_id_site: ID фурӯш аз сайт
        
    Returns:
        bool: True агар ҳаст
    """
    result = await session.execute(
        select(Order).where(Order.order_id_site == order_id_site)
    )
    order = result.scalar_one_or_none()
    return order is not None


