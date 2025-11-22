from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from bot.states import AddProxySG
from bot.database.requests import add_proxy, get_proxies, delete_proxy

router = Router()

# 1. Менюи Прокси
@router.message(F.text == "🌐 Мои прокси")
async def show_proxies(message: Message, session: AsyncSession):
    proxies = await get_proxies(session)
    
    text = "<b>🌐 Управление прокси</b>\n\n"
    text += "Прокси нужны, чтобы Playerok не блокировал аккаунты.\n"
    text += f"Всего прокси: {len(proxies)}\n\n"
    
    # Сохтани рӯйхат барои намоиш
    if proxies:
        for p in proxies:
            text += f"🔹 ID: {p.id} | {p.ip_port}\n"
    else:
        text += "Список пуст."

    # Тугмаҳо
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить прокси", callback_data="add_proxy_btn")],
        [InlineKeyboardButton(text="🗑 Удалить прокси", callback_data="del_proxy_btn")]
    ])
    
    await message.answer(text, reply_markup=kb, parse_mode="HTML")

# 2. Оғози иловакунӣ
@router.callback_query(F.data == "add_proxy_btn")
async def start_add_proxy(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Отправьте прокси в формате:\n"
        "<code>ip:port:user:pass</code>\n"
        "или\n"
        "<code>ip:port</code>", 
        parse_mode="HTML"
    )
    await state.set_state(AddProxySG.waiting_for_proxy)
    await callback.answer()

# 3. Сабти прокси
@router.message(AddProxySG.waiting_for_proxy)
async def process_add_proxy(message: Message, state: FSMContext, session: AsyncSession):
    proxy_data = message.text.strip()
    
    # Валидацияи оддӣ (санҷиш)
    if ":" not in proxy_data:
        await message.answer("❌ Формат неверный. Попробуйте снова.")
        return

    try:
        await add_proxy(session, proxy_data)
        await message.answer(f"✅ Прокси добавлен: {proxy_data}")
    except Exception as e:
        await message.answer(f"❌ Ошибка базы данных: {e}")
        
    await state.clear()

# 4. Удаление (меню)
@router.callback_query(F.data == "del_proxy_btn")
async def start_del_proxy(callback: CallbackQuery, session: AsyncSession):
    proxies = await get_proxies(session)
    if not proxies:
        await callback.answer("Нет прокси для удаления", show_alert=True)
        return

    # Сохтани тугмаҳо барои ҳар як прокси
    buttons = []
    for p in proxies:
        buttons.append([InlineKeyboardButton(text=f"❌ Удалить {p.ip_port}", callback_data=f"del_pxy_{p.id}")])
    
    buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="cancel_del")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    await callback.message.edit_text("Выберите прокси для удаления:", reply_markup=kb)

# 5. Удаление (амал)
@router.callback_query(F.data.startswith("del_pxy_"))
async def process_del_proxy(callback: CallbackQuery, session: AsyncSession):
    proxy_id = int(callback.data.split("_")[2])
    await delete_proxy(session, proxy_id)
    await callback.answer("Прокси удален!")
    await show_proxies(callback.message, session) # Бозгашт ба меню