"""
Идоракунии фурӯшҳо аз Telegram
Командаҳо барои дидани фурӯшҳо
"""
from aiogram import Router
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.requests.orders import get_orders
from bot.locales.ru import ORDERS_LIST, ORDER_ITEM


router = Router()


def create_orders_keyboard(page: int, total_pages: int) -> InlineKeyboardMarkup:
    """
    Сохтани клавиатураи пагинатсия
    
    Args:
        page: Саҳифаи ҷорӣ
        total_pages: Ҳамагӣ саҳифаҳо
        
    Returns:
        InlineKeyboardMarkup: Клавиатура
    """
    buttons = []
    
    # Тугмаҳои навигатсия
    nav_buttons = []
    
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="◀️ Назад", callback_data=f"orders_page_{page-1}")
        )
    
    nav_buttons.append(
        InlineKeyboardButton(text=f"{page+1}/{total_pages}", callback_data="orders_current")
    )
    
    if page < total_pages - 1:
        nav_buttons.append(
            InlineKeyboardButton(text="Вперёд ▶️", callback_data=f"orders_page_{page+1}")
        )
    
    buttons.append(nav_buttons)
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@router.message(Command("orders"))
async def cmd_orders(message: Message, session: AsyncSession):
    """
    Нишон додани рӯйхати фурӯшҳо
    БО ПАГИНАТСИЯ
    
    Истифода: /orders
    """
    user_id = message.from_user.id
    
    # Гирифтани фурӯшҳо
    orders = await get_orders(session, user_id=user_id)
    
    if not orders:
        await message.answer("📦 У вас пока нет заказов")
        return
    
    # Пагинатсия: 5 фурӯш дар як саҳифа
    page_size = 5
    page = 0
    total_pages = (len(orders) + page_size - 1) // page_size
    
    # Фурӯшҳои саҳифаи ҷорӣ
    start_idx = page * page_size
    end_idx = start_idx + page_size
    page_orders = orders[start_idx:end_idx]
    
    # Сохтани матн
    orders_text = ""
    for order in page_orders:
        orders_text += ORDER_ITEM.format(
            order_id=order.order_id_site,
            buyer=order.buyer_name,
            product=order.title,
            amount=order.price,
            status=order.status
        ) + "\n\n"
    
    text = ORDERS_LIST.format(
        orders_list=orders_text,
        total=len(orders)
    )
    
    # Клавиатура
    keyboard = create_orders_keyboard(page, total_pages) if total_pages > 1 else None
    
    await message.answer(text, reply_markup=keyboard)


@router.callback_query(lambda c: c.data and c.data.startswith("orders_page_"))
async def process_orders_page(callback: CallbackQuery, session: AsyncSession):
    """Коркарди пагинатсия"""
    page = int(callback.data.split("_")[-1])
    user_id = callback.from_user.id
    
    # Гирифтани фурӯшҳо
    orders = await get_orders(session, user_id=user_id)
    
    # Пагинатсия
    page_size = 5
    total_pages = (len(orders) + page_size - 1) // page_size
    
    start_idx = page * page_size
    end_idx = start_idx + page_size
    page_orders = orders[start_idx:end_idx]
    
    # Сохтани матн
    orders_text = ""
    for order in page_orders:
        orders_text += ORDER_ITEM.format(
            order_id=order.order_id_site,
            buyer=order.buyer_name,
            product=order.title,
            amount=order.price,
            status=order.status
        ) + "\n\n"
    
    text = ORDERS_LIST.format(
        orders_list=orders_text,
        total=len(orders)
    )
    
    # Клавиатура
    keyboard = create_orders_keyboard(page, total_pages)
    
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@router.callback_query(lambda c: c.data == "orders_current")
async def process_orders_current(callback: CallbackQuery):
    """Тугмаи саҳифаи ҷорӣ (ҳеҷ кор намекунад)"""
    await callback.answer()
