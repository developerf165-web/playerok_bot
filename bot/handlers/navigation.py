from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.requests import get_user_stats

router = Router()

@router.message(F.text == "👤 Профиль")
async def show_profile(message: Message, session: AsyncSession):
    user = message.from_user
    stats = await get_user_stats(session, user.id)
    
    text = (
        f"<b>👤 Ваш Профиль</b>\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"👤 Username: @{user.username}\n\n"
        f"🔐 Аккаунтов: {stats['accounts_count']}\n"
        f"🌐 Прокси: {stats['proxies_count']}\n"
        f"📅 Подписка: <b>Бессрочная</b>"
    )
    await message.answer(text, parse_mode="HTML")

@router.message(F.text == "📊 Статистика")
async def show_stats(message: Message):
    # Ин ҷо баъдтар омори фурӯшро мегузорем
    text = (
        "<b>📊 Общая статистика</b>\n\n"
        "💰 Продано товаров: 0\n"
        "💵 Заработано: 0 ₽\n"
        "📉 Авто-поднятий: 0\n"
        "✉️ Ответов в чатах: 0"
    )
    await message.answer(text, parse_mode="HTML")

@router.message(F.text.in_({"📦 Заказы", "💬 Чаты"}))
async def show_placeholder(message: Message):
    await message.answer("🚧 Ин бахш дар ҳоли омодасозӣ аст.\n\nБарои кор кардани ин бахш, аввал бояд аккаунтҳо фаъол бошанд.")

@router.message(F.text == "⚙️ Настройки")
async def show_settings(message: Message):
    text = "⚙️ <b>Настройки бота</b>\n\nЗдесь можно будет настроить авто-ответчик и шаблоны."
    await message.answer(text, parse_mode="HTML")