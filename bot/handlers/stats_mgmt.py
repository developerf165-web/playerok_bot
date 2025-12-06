"""
Роутер для отображения статистики продаж
Показывает реальные данные из базы данных
"""
from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta

from bot.database.models import Order, Account
from bot.database.requests import get_accounts, get_orders
from bot.utils.debug_logger import log_info

router = Router()


@router.message(F.text == "📊 Статистика")
async def show_statistics(message: Message, session: AsyncSession):
    """Отображение статистики продаж пользователя"""
    user_id = message.from_user.id
    log_info(f"Пользователь {user_id} открыл статистику")
    
    try:
        # Получаем аккаунты пользователя
        accounts = await get_accounts(session, user_id=user_id)
        account_ids = [acc.id for acc in accounts] if accounts else []
        
        if not account_ids:
            await message.answer(
                "📊 <b>Статистика</b>\n\n"
                "❌ У вас пока нет аккаунтов.\n"
                "Добавьте аккаунт, чтобы начать отслеживать статистику.",
                parse_mode="HTML"
            )
            return
        
        # Получаем все заказы пользователя
        orders = await get_orders(session, account_id=None)
        user_orders = [o for o in orders if o.account_id in account_ids]
        
        # Статистика за все время
        total_orders = len(user_orders)
        completed_orders = len([o for o in user_orders if o.status == "completed"])
        delivered_orders = len([o for o in user_orders if o.status == "delivered"])
        new_orders = len([o for o in user_orders if o.status == "new"])
        
        # Подсчет дохода (сумма всех заказов)
        total_income = 0
        for order in user_orders:
            try:
                # Пытаемся извлечь число из строки цены (например "100 ₽" -> 100)
                price_str = order.price.replace("₽", "").replace(" ", "").replace(",", ".")
                price_value = float(price_str)
                total_income += price_value
            except (ValueError, AttributeError):
                pass
        
        # Статистика за сегодня
        today = datetime.now().date()
        today_orders = [
            o for o in user_orders 
            if o.created_at and o.created_at.date() == today
        ]
        today_income = 0
        for order in today_orders:
            try:
                price_str = order.price.replace("₽", "").replace(" ", "").replace(",", ".")
                price_value = float(price_str)
                today_income += price_value
            except (ValueError, AttributeError):
                pass
        
        # Статистика за неделю
        week_ago = datetime.now() - timedelta(days=7)
        week_orders = [
            o for o in user_orders 
            if o.created_at and o.created_at >= week_ago
        ]
        week_income = 0
        for order in week_orders:
            try:
                price_str = order.price.replace("₽", "").replace(" ", "").replace(",", ".")
                price_value = float(price_str)
                week_income += price_value
            except (ValueError, AttributeError):
                pass
        
        # Подсчет активных аккаунтов
        active_accounts = len([acc for acc in accounts if acc.is_active])
        
        # Формируем текст
        text = (
            "<b>📊 Статистика продаж</b>\n\n"
            f"<b>📈 За все время:</b>\n"
            f"💰 Всего заказов: <b>{total_orders}</b>\n"
            f"✅ Выполнено: <b>{completed_orders}</b>\n"
            f"🚚 Доставлено: <b>{delivered_orders}</b>\n"
            f"🆕 Новых: <b>{new_orders}</b>\n"
            f"💵 Заработано: <b>{total_income:.2f} ₽</b>\n\n"
            
            f"<b>📅 За неделю:</b>\n"
            f"💰 Заказов: <b>{len(week_orders)}</b>\n"
            f"💵 Заработано: <b>{week_income:.2f} ₽</b>\n\n"
            
            f"<b>📆 Сегодня:</b>\n"
            f"💰 Заказов: <b>{len(today_orders)}</b>\n"
            f"💵 Заработано: <b>{today_income:.2f} ₽</b>\n\n"
            
            f"<b>🔐 Аккаунты:</b>\n"
            f"🟢 Активных: <b>{active_accounts}</b>\n"
            f"📋 Всего: <b>{len(accounts)}</b>"
        )
        
        await message.answer(text, parse_mode="HTML")
        
    except Exception as e:
        log_info(f"Ошибка при получении статистики: {e}")
        await message.answer(
            "❌ <b>Ошибка при получении статистики</b>\n\n"
            f"Попробуйте позже.\n"
            f"Ошибка: {str(e)}",
            parse_mode="HTML"
        )



