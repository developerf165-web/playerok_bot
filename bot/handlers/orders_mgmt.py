"""
Роутер для управления заказами
Показывает историю заказов пользователя с фильтрацией
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.requests import get_orders
from bot.utils.debug_logger import log_info

router = Router()


@router.message(F.text == "📦 Заказы")
async def show_orders_menu(message: Message, session: AsyncSession):
    """Показ меню заказов с фильтрацией"""
    user_id = message.from_user.id
    log_info(f"Пользователь {user_id} открыл заказы")
    
    # Получаем все заказы пользователя
    orders = await get_orders(session, user_id=user_id)
    
    if not orders:
        await message.answer(
            "📭 <b>История заказов пуста.</b>\n\n"
            "Как только бот найдет новые продажи, они появятся здесь.",
            parse_mode="HTML"
        )
        return
    
    # Подсчет по статусам
    new_count = len([o for o in orders if o.status == "new"])
    delivered_count = len([o for o in orders if o.status == "delivered"])
    completed_count = len([o for o in orders if o.status == "completed"])
    
    text = (
        "<b>📦 Управление заказами</b>\n\n"
        f"📊 Всего заказов: <b>{len(orders)}</b>\n"
        f"🆕 Новых: <b>{new_count}</b>\n"
        f"🚚 Доставлено: <b>{delivered_count}</b>\n"
        f"✅ Выполнено: <b>{completed_count}</b>\n\n"
        "Выберите фильтр:"
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Все заказы", callback_data="orders_all")],
        [
            InlineKeyboardButton(text=f"🆕 Новые ({new_count})", callback_data="orders_new"),
            InlineKeyboardButton(text=f"🚚 Доставлено ({delivered_count})", callback_data="orders_delivered")
        ],
        [InlineKeyboardButton(text=f"✅ Выполнено ({completed_count})", callback_data="orders_completed")]
    ])
    
    await message.answer(text, reply_markup=kb, parse_mode="HTML")


@router.callback_query(F.data.startswith("orders_"))
async def show_filtered_orders(callback: CallbackQuery, session: AsyncSession):
    """Показ заказов с фильтрацией по статусу"""
    user_id = callback.from_user.id
    filter_type = callback.data.split("_")[1]  # all, new, delivered, completed
    
    # Определяем статус для фильтра
    status = None
    filter_name = "Все заказы"
    if filter_type == "new":
        status = "new"
        filter_name = "🆕 Новые заказы"
    elif filter_type == "delivered":
        status = "delivered"
        filter_name = "🚚 Доставленные заказы"
    elif filter_type == "completed":
        status = "completed"
        filter_name = "✅ Выполненные заказы"
    
    # Получаем заказы
    orders = await get_orders(session, user_id=user_id, status=status)
    
    if not orders:
        await callback.answer("Нет заказов с таким статусом", show_alert=True)
        return
    
    # Ограничиваем вывод (первые 20 заказов)
    orders_to_show = orders[:20]
    
    text = f"<b>{filter_name}</b>\n\n"
    
    for order in orders_to_show:
        # Иконка по статусу
        icon = "🆕"
        if order.status == "delivered":
            icon = "🚚"
        elif order.status == "completed":
            icon = "✅"
        
        # Форматируем дату
        date_str = order.created_at.strftime('%d.%m.%Y %H:%M') if order.created_at else "—"
        
        text += (
            f"{icon} <b>{order.title}</b>\n"
            f"👤 Покупатель: {order.buyer_name}\n"
            f"💰 Цена: {order.price} | ID: {order.order_id_site}\n"
            f"📅 {date_str}\n"
            f"───────────────\n"
        )
    
    if len(orders) > 20:
        text += f"\n<i>Показано 20 из {len(orders)} заказов</i>"
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад к фильтрам", callback_data="orders_back")]
    ])
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "orders_back")
async def back_to_orders_menu(callback: CallbackQuery, session: AsyncSession):
    """Возврат к меню фильтров"""
    user_id = callback.from_user.id
    orders = await get_orders(session, user_id=user_id)
    
    if not orders:
        await callback.answer("Нет заказов", show_alert=True)
        return
    
    new_count = len([o for o in orders if o.status == "new"])
    delivered_count = len([o for o in orders if o.status == "delivered"])
    completed_count = len([o for o in orders if o.status == "completed"])
    
    text = (
        "<b>📦 Управление заказами</b>\n\n"
        f"📊 Всего заказов: <b>{len(orders)}</b>\n"
        f"🆕 Новых: <b>{new_count}</b>\n"
        f"🚚 Доставлено: <b>{delivered_count}</b>\n"
        f"✅ Выполнено: <b>{completed_count}</b>\n\n"
        "Выберите фильтр:"
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Все заказы", callback_data="orders_all")],
        [
            InlineKeyboardButton(text=f"🆕 Новые ({new_count})", callback_data="orders_new"),
            InlineKeyboardButton(text=f"🚚 Доставлено ({delivered_count})", callback_data="orders_delivered")
        ],
        [InlineKeyboardButton(text=f"✅ Выполнено ({completed_count})", callback_data="orders_completed")]
    ])
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()