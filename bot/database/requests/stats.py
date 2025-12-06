"""
Функции для получения статистики
Важно для отображения данных пользователю
"""
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.requests.accounts import get_accounts
from bot.database.requests.proxies import get_proxies
from bot.database.requests.orders import get_orders


async def get_user_stats(session: AsyncSession, user_id: int):
    """
    Получение общей статистики пользователя
    Используется для отображения в профиле
    
    Возвращает:
    - accounts_count: Количество аккаунтов
    - proxies_count: Количество прокси
    - orders_count: Количество заказов
    - total_income: Общий доход
    """
    # Получаем данные пользователя
    accounts = await get_accounts(session, user_id=user_id)
    account_ids = [acc.id for acc in accounts] if accounts else []
    
    # Получаем прокси пользователя (через его аккаунты)
    proxies = await get_proxies(session, user_id=user_id)
    
    # Получаем заказы пользователя
    all_orders = await get_orders(session, account_id=None)
    user_orders = [o for o in all_orders if o.account_id in account_ids]
    
    # Подсчет дохода
    total_income = 0
    for order in user_orders:
        try:
            # Извлекаем число из строки цены (например "100 ₽" -> 100)
            price_str = order.price.replace("₽", "").replace(" ", "").replace(",", ".")
            price_value = float(price_str)
            total_income += price_value
        except (ValueError, AttributeError):
            pass
    
    return {
        "accounts_count": len(accounts),
        "proxies_count": len(proxies),
        "orders_count": len(user_orders),
        "total_income": total_income
    }



