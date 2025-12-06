from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.requests import get_user_stats

router = Router()

# ═══════════════════════════════════════════════════════════════════
#                       ПРОФИЛЬ
# ═══════════════════════════════════════════════════════════════════

@router.message(F.text == "👤 Профиль")
async def show_profile(message: Message, session: AsyncSession):
    user = message.from_user
    stats = await get_user_stats(session, user.id)
    
    text = (
        f"<b>👤 Ваш Профиль</b>\n\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"👤 Username: @{user.username or 'не задан'}\n"
        f"👤 Имя: {user.first_name or 'не задано'}\n\n"
        f"<b>📊 Статистика:</b>\n"
        f"🔐 Аккаунтов: <b>{stats['accounts_count']}</b>\n"
        f"🌐 Прокси: <b>{stats['proxies_count']}</b>\n"
        f"📦 Заказов: <b>{stats.get('orders_count', 0)}</b>\n"
        f"💰 Заработано: <b>{stats.get('total_income', 0):.2f} ₽</b>\n\n"
        f"📅 Подписка: <b>Бессрочная ✅</b>"
    )
    await message.answer(text, parse_mode="HTML")

# ═══════════════════════════════════════════════════════════════════
#                       СПРАВКА И ПОДДЕРЖКА
# ═══════════════════════════════════════════════════════════════════

@router.message(F.text == "ℹ️ Справка")
async def show_help_info(message: Message):
    """Справочная информация о боте"""
    text = (
        "<b>ℹ️ Справка</b>\n\n"
        "<b>🤖 Возможности бота:</b>\n\n"
        "🔐 <b>Аккаунты</b>\n"
        "  • Добавление и управление\n"
        "  • Автоматическая работа\n"
        "  • Мониторинг статуса\n\n"
        "🌐 <b>Прокси</b>\n"
        "  • Защита от блокировок\n"
        "  • Привязка к аккаунтам\n\n"
        "📦 <b>Заказы</b>\n"
        "  • Автоматический сбор\n"
        "  • Фильтрация по статусу\n"
        "  • История продаж\n\n"
        "💬 <b>Чаты</b>\n"
        "  • Автоответчик\n"
        "  • Ручные ответы\n\n"
        "📊 <b>Статистика</b>\n"
        "  • Доход за период\n"
        "  • Активность аккаунтов\n\n"
        "❓ Вопросы? → /faq\n"
        "📧 Поддержка: @admin"
    )
    await message.answer(text, parse_mode="HTML")

@router.message(F.text == "📞 Поддержка")
async def show_support_info(message: Message):
    """Контактная информация поддержки"""
    text = (
        "<b>📞 Поддержка</b>\n\n"
        "Если у вас возникли вопросы или проблемы:\n\n"
        "📧 Telegram: @admin\n"
        "⏰ Время работы: 9:00 - 22:00 (UTC+5)\n\n"
        "<b>🔍 Перед обращением:</b>\n"
        "1. Проверьте /faq\n"
        "2. Убедитесь, что прокси работает\n"
        "3. Проверьте статус аккаунтов\n\n"
        "💡 Мы ответим в течение 1-2 часов!"
    )
    await message.answer(text, parse_mode="HTML")

# Статистика теперь обрабатывается в stats_mgmt.py
# Заказы обрабатываются в orders_mgmt.py
# Настройки обрабатываются в settings_mgmt.py