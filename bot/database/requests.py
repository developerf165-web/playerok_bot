from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.models import Account
from bot.utils.security import encrypt_data
from bot.database.models import Order
from bot.database.models import AutoItem, AutoKey


async def delete_proxy(session: AsyncSession, proxy_id: int):
    """Нест кардани прокси"""
    await session.execute(delete(Proxy).where(Proxy.id == proxy_id))
    await session.commit()

# --- USER STATS REQUESTS ---

async def get_user_stats(session: AsyncSession, user_id: int):
    """Омори умумӣ (барои тугмаи Статистика/Профиль)"""
    # Ин ҷо метавонем миқдори аккаунтҳо, заказҳо ва ғайраро ҳисоб кунем
    accounts = await get_accounts(session)
    proxies = await get_proxies(session)
    return {
        "accounts_count": len(accounts),
        "proxies_count": len(proxies)
    }

# --- SETTINGS REQUESTS ---

async def update_account_settings(session: AsyncSession, account_id: int, auto_reply: bool = None, text: str = None):
    """Навсозии танзимоти аккаунт"""
    account = await session.get(Account, account_id)
    if account:
        if auto_reply is not None:
            account.auto_reply_enabled = auto_reply
        if text is not None:
            account.welcome_text = text
        await session.commit()


async def add_key(session: AsyncSession, item_id: int, data: str):
    """Иловаи код ба склад"""
    new_key = AutoKey(item_id=item_id, data=data, is_used=False)
    session.add(new_key)
    await session.commit()

async def get_goods_list(session: AsyncSession):
    """Гирифтани рӯйхати категорияҳо"""
    res = await session.execute(select(AutoItem))
    return res.scalars().all()

async def fetch_valid_key(session: AsyncSession, order_title: str):
    """
    Муҳимтарин функсия!
    Номи заказро мегирад, ба 'trigger_word' муқоиса мекунад
    ва як калиди тозаро бармегардонад.
    """
    # 1. Ҳамаи категорияҳоро мегирем
    items_res = await session.execute(select(AutoItem))
    items = items_res.scalars().all()

    target_item = None
    for item in items:
        # Агар триггер дар номи заказ бошад (масалан "Gems" дар "80 Gems Fast")
        if item.trigger_word.lower() in order_title.lower():
            target_item = item
            break
    
    if not target_item:
        return None # Барои ин мол авто-выдача надорем

    # 2. Як калиди истифоданашударо меёбем
    key_res = await session.execute(
        select(AutoKey)
        .where(AutoKey.item_id == target_item.id, AutoKey.is_used == False)
        .limit(1)
    )
    key = key_res.scalar_one_or_none()

    if key:
        # Калидро "Used" мекунем, то ба дигар кас наравад
        key.is_used = True
        await session.commit()
        return key.data # Матни кодро бармегардонем
    
    return None # Мол тамом шудааст



"""
Функции для работы с базой данных
"""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.models import Account, User, Proxy, Order, AutoItem, AutoKey
from bot.utils.encryption import encrypt_data, decrypt_data


# ════════════════════════════════════════════════════════════
#                    РАБОТА С ПОЛЬЗОВАТЕЛЯМИ
# ════════════════════════════════════════════════════════════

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


# ════════════════════════════════════════════════════════════
#                    РАБОТА С АККАУНТАМИ
# ════════════════════════════════════════════════════════════

async def add_account(session: AsyncSession, user_id: int, name: str, cookie: str):
    """
    Добавление нового аккаунта
    
    Args:
        user_id: ID пользователя Telegram
        name: Название аккаунта (логин с сайта)
        cookie: JSON с cookies
    """
    encrypted_cookie = encrypt_data(cookie)
    
    new_account = Account(
        user_id=user_id,
        name=name,
        cookie_data=encrypted_cookie,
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


# ════════════════════════════════════════════════════════════
#                    РАБОТА С ЗАКАЗАМИ
# ════════════════════════════════════════════════════════════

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


async def get_orders(session: AsyncSession, account_id: int = None, status: str = None):
    """Получение списка заказов"""
    query = select(Order)
    
    if account_id:
        query = query.where(Order.account_id == account_id)
    if status:
        query = query.where(Order.status == status)
    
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


# ════════════════════════════════════════════════════════════
#                    РАБОТА С ПРОКСИ
# ════════════════════════════════════════════════════════════

async def add_proxy(session: AsyncSession, ip_port: str, auth: str = None):
    """Добавление прокси"""
    new_proxy = Proxy(
        ip_port=ip_port,
        auth=auth,
        is_active=True
    )
    session.add(new_proxy)
    await session.commit()
    return new_proxy


async def get_proxies(session: AsyncSession, is_active: bool = None):
    """Получение списка прокси"""
    query = select(Proxy)
    if is_active is not None:
        query = query.where(Proxy.is_active == is_active)
    
    result = await session.execute(query)
    return result.scalars().all()


# ════════════════════════════════════════════════════════════
#                    РАБОТА С АВТО-ТОВАРАМИ
# ════════════════════════════════════════════════════════════

async def add_auto_item(session: AsyncSession, trigger_word: str, name: str):
    """Добавление авто-товара"""
    new_item = AutoItem(
        trigger_word=trigger_word.lower(),
        name=name
    )
    session.add(new_item)
    await session.commit()
    return new_item


async def get_auto_items(session: AsyncSession):
    """Получение списка авто-товаров"""
    result = await session.execute(select(AutoItem))
    return result.scalars().all()


async def add_auto_key(session: AsyncSession, item_id: int, data: str):
    """Добавление ключа к авто-товару"""
    new_key = AutoKey(
        item_id=item_id,
        data=data,
        is_used=False
    )
    session.add(new_key)
    await session.commit()
    return new_key


async def get_unused_key(session: AsyncSession, item_id: int):
    """Получение неиспользованного ключа"""
    result = await session.execute(
        select(AutoKey)
        .where(AutoKey.item_id == item_id)
        .where(AutoKey.is_used == False)
        .limit(1)
    )
    key = result.scalar_one_or_none()
    
    if key:
        key.is_used = True
        await session.commit()
    
    return key