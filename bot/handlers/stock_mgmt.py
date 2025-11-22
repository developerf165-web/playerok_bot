from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.requests import add_auto_item, add_key, get_goods_list

router = Router()

class StockSG(StatesGroup):
    waiting_name = State()
    waiting_trigger = State()
    waiting_key_data = State()
    selected_item_id = State()

# Менюи асосӣ
@router.message(F.text == "📦 Склад") # Агар тугмаи '📦 Склад'-ро илова кунед дар main_kbs
# Ё муваққатан ҳамчун команда:
@router.message(F.command("stock"))
async def show_stock(message: Message, session: AsyncSession):
    items = await get_goods_list(session)
    
    text = "<b>📦 Склад (Авто-выдача)</b>\n\nКатегорияҳо:"
    
    kb = InlineKeyboardMarkup(inline_keyboard=[])
    for item in items:
        kb.inline_keyboard.append([
            InlineKeyboardButton(text=f"📂 {item.name} (Trig: {item.trigger_word})", callback_data=f"add_k_{item.id}")
        ])
    
    kb.inline_keyboard.append([InlineKeyboardButton(text="➕ Создать категорию", callback_data="new_cat")])
    
    await message.answer(text, reply_markup=kb, parse_mode="HTML")

# 1. Сохтани категория
@router.callback_query(F.data == "new_cat")
async def start_new_cat(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Нами молро нависед (барои худатон, масалан: Brawl Gems):")
    await state.set_state(StockSG.waiting_name)
    await callback.answer()

@router.message(StockSG.waiting_name)
async def cat_name_set(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Акнун <b>Калимаи калиди (Trigger)</b>-ро нависед.\nАгар дар номи заказ ҳамин калима бошад, бот молро медиҳад.\n\nМасалан: <code>Gems</code> ё <code>V-Bucks</code>")
    await state.set_state(StockSG.waiting_trigger)

@router.message(StockSG.waiting_trigger)
async def cat_trigger_set(message: Message, state: FSMContext, session: AsyncSession):
    data = await state.get_data()
    await add_auto_item(session, data['name'], message.text)
    await message.answer(f"✅ Категория <b>{data['name']}</b> сохта шуд!", parse_mode="HTML")
    await state.clear()

# 2. Иловаи мол (Key)
@router.callback_query(F.data.startswith("add_k_"))
async def start_add_key(callback: CallbackQuery, state: FSMContext):
    item_id = int(callback.data.split("_")[2])
    await state.update_data(item_id=item_id)
    await callback.message.answer("📤 Код ё маълумоти аккаунт (login:pass)-ро фиристед:")
    await state.set_state(StockSG.waiting_key_data)
    await callback.answer()

@router.message(StockSG.waiting_key_data)
async def save_key(message: Message, state: FSMContext, session: AsyncSession):
    data = await state.get_data()
    await add_key(session, data['item_id'], message.text)
    await message.answer("✅ Мол ба склад илова шуд!")
    await state.clear()