"""
Функции для работы со складом (авто-выдача товаров)
"""
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.models import AutoItem, AutoKey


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


async def get_auto_item_by_id(session: AsyncSession, item_id: int):
    """Получение категории по ID"""
    result = await session.execute(
        select(AutoItem).where(AutoItem.id == item_id)
    )
    return result.scalar_one_or_none()


async def delete_auto_item(session: AsyncSession, item_id: int):
    """
    Удаление категории товара вместе со всеми ключами
    
    Сначала удаляем все ключи, затем саму категорию
    """
    # Удаляем все ключи этой категории
    await session.execute(delete(AutoKey).where(AutoKey.item_id == item_id))
    
    # Удаляем саму категорию
    await session.execute(delete(AutoItem).where(AutoItem.id == item_id))
    
    await session.commit()


async def get_goods_list(session: AsyncSession):
    """Получение списка категорий товаров (алиас для get_auto_items)"""
    return await get_auto_items(session)


async def get_keys_by_item(session: AsyncSession, item_id: int):
    """Получение всех ключей для категории"""
    result = await session.execute(
        select(AutoKey).where(AutoKey.item_id == item_id)
    )
    return result.scalars().all()


async def delete_key(session: AsyncSession, key_id: int):
    """Удаление ключа"""
    await session.execute(delete(AutoKey).where(AutoKey.id == key_id))
    await session.commit()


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


async def add_key(session: AsyncSession, item_id: int, data: str):
    """Добавление ключа (алиас для add_auto_key)"""
    return await add_auto_key(session, item_id, data)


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


async def fetch_valid_key(session: AsyncSession, order_title: str):
    """
    Важнейшая функция для авто-выдачи!
    Находит товар по trigger_word в названии заказа и возвращает неиспользованный ключ
    """
    # 1. Получаем все категории
    items_res = await session.execute(select(AutoItem))
    items = items_res.scalars().all()

    target_item = None
    for item in items:
        # Если триггер есть в названии заказа (например "Gems" в "80 Gems Fast")
        if item.trigger_word.lower() in order_title.lower():
            target_item = item
            break
    
    if not target_item:
        return None  # Для этого товара нет авто-выдачи

    # 2. Ищем неиспользованный ключ
    key_res = await session.execute(
        select(AutoKey)
        .where(AutoKey.item_id == target_item.id, AutoKey.is_used == False)
        .limit(1)
    )
    key = key_res.scalar_one_or_none()

    if key:
        # Помечаем ключ как использованный
        key.is_used = True
        await session.commit()
        return key.data  # Возвращаем данные ключа
    
    return None  # Товар закончился
