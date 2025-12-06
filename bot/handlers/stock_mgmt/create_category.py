"""
Модуль для создания новой категории товаров
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from bot.states import StockSG
from bot.database.requests import add_auto_item
from bot.utils.debug_logger import log_error

router = Router()


@router.callback_query(F.data == "new_cat")
async def start_new_cat(callback: CallbackQuery, state: FSMContext):
    """Начало создания новой категории"""
    await callback.message.answer(
        "📝 <b>Создание категории</b>\n\n"
        "Введите название товара (для вас, например: <b>Brawl Stars Gems</b>):",
        parse_mode="HTML"
    )
    await state.set_state(StockSG.waiting_name)
    await callback.answer()


@router.message(StockSG.waiting_name)
async def cat_name_set(message: Message, state: FSMContext):
    """Сохранение названия категории"""
    await state.update_data(name=message.text)
    await message.answer(
        "🔑 Теперь введите <b>ключевое слово (триггер)</b>.\n\n"
        "Если в названии заказа будет это слово, бот автоматически выдаст товар.\n\n"
        "Примеры:\n"
        "• <code>Gems</code> - для заказов с \"Gems\"\n"
        "• <code>V-Bucks</code> - для заказов с \"V-Bucks\"\n"
        "• <code>Steam</code> - для заказов со \"Steam\"",
        parse_mode="HTML"
    )
    await state.set_state(StockSG.waiting_trigger)


@router.message(StockSG.waiting_trigger)
async def cat_trigger_set(message: Message, state: FSMContext, session: AsyncSession):
    """Создание категории с триггером"""
    try:
        data = await state.get_data()
        await add_auto_item(session, message.text.strip(), data['name'])
        await message.answer(
            f"✅ Категория <b>{data['name']}</b> создана!\n"
            f"Триггер: <code>{message.text.strip()}</code>\n\n"
            f"Теперь добавьте товары в эту категорию.",
            parse_mode="HTML"
        )
        await state.clear()
    except Exception as e:
        log_error(f"Ошибка при создании категории: {e}")
        await message.answer(f"❌ Ошибка: {e}")
        await state.clear()



