"""
Модуль для добавления товаров в категорию
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from bot.states import StockSG
from bot.database.requests import get_auto_item_by_id, add_key
from bot.utils.debug_logger import log_error

router = Router()


@router.callback_query(F.data.startswith("add_k_"))
async def start_add_key(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    """Начало добавления товара в категорию"""
    item_id = int(callback.data.split("_")[2])
    await state.update_data(item_id=item_id)
    
    item = await get_auto_item_by_id(session, item_id)
    if item:
        await callback.message.answer(
            f"📤 <b>Добавление товара в: {item.name}</b>\n\n"
            f"Отправьте код или данные аккаунта:\n"
            f"• Код активации\n"
            f"• Логин:пароль\n"
            f"• Другие данные товара",
            parse_mode="HTML"
        )
    else:
        await callback.message.answer("📤 Отправьте код или данные аккаунта (login:pass):")
    
    await state.set_state(StockSG.waiting_key_data)
    await callback.answer()


@router.message(StockSG.waiting_key_data)
async def save_key(message: Message, state: FSMContext, session: AsyncSession):
    """Сохранение товара в категорию"""
    try:
        data = await state.get_data()
        await add_key(session, data['item_id'], message.text)
        await message.answer("✅ Товар добавлен в склад!")
        await state.clear()
    except Exception as e:
        log_error(f"Ошибка при добавлении товара: {e}")
        await message.answer(f"❌ Ошибка: {e}")
        await state.clear()



