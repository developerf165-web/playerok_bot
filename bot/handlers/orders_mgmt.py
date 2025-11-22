from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.requests import get_orders

router = Router()

@router.message(F.text == "📦 Заказы")
async def show_orders_history(message: Message, session: AsyncSession):
    orders = await get_orders(session)
    
    if not orders:
        await message.answer("📭 <b>История заказов пуста.</b>\nКак только бот найдет новые продажи, они появятся здесь.", parse_mode="HTML")
        return

    text = "<b>📦 Последние заказы (History):</b>\n\n"
    
    for order in orders:
        # Икона аз рӯи статус
        icon = "🆕"
        if order.status == "delivered": icon = "✅"
        
        text += (
            f"{icon} <b>{order.title}</b>\n"
            f"👤 Покупатель: {order.buyer_name}\n"
            f"💰 Цена: {order.price} | ID: {order.order_id_site}\n"
            f"📅 {order.created_at.strftime('%d.%m %H:%M')}\n"
            f"───────────────\n"
        )
    
    await message.answer(text, parse_mode="HTML")