from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.models import Account
from bot.utils.security import encrypt_data
from bot.database.models import Order
from bot.database.models import AutoItem, AutoKey

# Функсия барои илова кардани аккаунт
async def add_account(session: AsyncSession, name: str, cookie: str):
    encrypted_cookie = encrypt_data(cookie) # Аввал шифр мекунем
    
    new_account = Account(
        name=name,
        cookie_data=encrypted_cookie,
        is_active=True
    )
    session.add(new_account)
    await session.commit()

# Функсия барои гирифтани рӯйхати аккаунтҳо
async def get_accounts(session: AsyncSession):
    result = await session.execute(select(Account))
    return result.scalars().all()

from bot.database.models import Proxy, User
from sqlalchemy import delete

# --- PROXY REQUESTS ---

async def add_proxy(session: AsyncSession, proxy_string: str):
    """
    Сабти прокси нав.
    Формат: ip:port:login:pass ё ip:port
    """
    # Соддагардонӣ: Мо проксиро ҳамчун як сатр мегирем
    new_proxy = Proxy(ip_port=proxy_string, is_active=True)
    session.add(new_proxy)
    await session.commit()

async def get_proxies(session: AsyncSession):
    """Гирифтани ҳамаи проксиҳо"""
    result = await session.execute(select(Proxy))
    return result.scalars().all()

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


# --- ORDER REQUESTS ---

async def add_order(session: AsyncSession, account_id: int, site_id: str, title: str, price: str, buyer: str):
    """
    Сабти закази нав дар база.
    Агар заказ аллакай бошад, ҳеҷ кор намекунад (барои такрор нашудан).
    """
    # Санҷиш: оё ин заказ аллакай ҳаст?
    existing = await session.execute(select(Order).where(Order.order_id_site == site_id))
    if existing.scalar_one_or_none():
        return False # Заказ аллакай ҳаст

    new_order = Order(
        account_id=account_id,
        order_id_site=site_id,
        title=title,
        price=price,
        buyer_name=buyer,
        status="new"
    )
    session.add(new_order)
    await session.commit()
    return True

async def get_orders(session: AsyncSession, limit: int = 10):
    """Гирифтани рӯйхати заказҳои охирин"""
    result = await session.execute(
        select(Order).order_by(Order.created_at.desc()).limit(limit)
    )
    return result.scalars().all()


async def add_auto_item(session: AsyncSession, name: str, trigger: str):
    """Иловаи категорияи нав"""
    new_item = AutoItem(name=name, trigger_word=trigger)
    session.add(new_item)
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