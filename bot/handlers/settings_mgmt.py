from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.requests import get_accounts, update_account_settings

router = Router()

class SettingsSG(StatesGroup):
    waiting_for_text = State()
    selected_account_id = State()

# 1. Главное меню настроек (выбор аккаунта)
@router.message(F.text == "⚙️ Настройки")
async def show_settings_menu(message: Message, session: AsyncSession):
    accounts = await get_accounts(session)
    
    if not accounts:
        await message.answer("❌ Сначала добавьте хотя бы один аккаунт!")
        return

    text = "<b>⚙️ Настройки аккаунтов</b>\n\nКакой аккаунт вы хотите настроить?"
    
    # Кнопки — по одному аккаунту
    buttons = []
    for acc in accounts:
        buttons.append([InlineKeyboardButton(text=f"🔧 {acc.name}", callback_data=f"set_acc_{acc.id}")])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer(text, reply_markup=kb, parse_mode="HTML")

# 2. Панель управления одним аккаунтом
@router.callback_query(F.data.startswith("set_acc_"))
async def account_settings_panel(callback: CallbackQuery, session: AsyncSession):
    acc_id = int(callback.data.split("_")[2])
    
    # Простой поиск аккаунта (можно заменить на get_account_by_id)
    accounts = await get_accounts(session)
    account = next((a for a in accounts if a.id == acc_id), None)
    
    if not account:
        await callback.answer("Аккаунт не найден", show_alert=True)
        return

    # Отображение текущих настроек
    status_reply = "🟢 Включено" if account.auto_reply_enabled else "🔴 Выключено"
    current_text = account.welcome_text if account.welcome_text else "— не задано —"

    text = (
        f"<b>⚙️ Настройки: {account.name}</b>\n\n"
        f"🤖 Автоответчик: <b>{status_reply}</b>\n"
        f"📄 Текст приветствия:\n<i>{current_text}</i>"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=f"Переключить автоответчик ({status_reply})",
                callback_data=f"tog_reply_{acc_id}"
            )
        ],
        [InlineKeyboardButton(text="✏️ Изменить текст", callback_data=f"edit_text_{acc_id}")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_settings")]
    ])
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")

# 3. Переключение (On/Off)
@router.callback_query(F.data.startswith("tog_reply_"))
async def toggle_auto_reply(callback: CallbackQuery, session: AsyncSession):
    acc_id = int(callback.data.split("_")[2])
    
    accounts = await get_accounts(session)
    account = next((a for a in accounts if a.id == acc_id), None)
    
    new_state = not account.auto_reply_enabled
    await update_account_settings(session, acc_id, auto_reply=new_state)
    
    # Обновляем интерфейс
    await account_settings_panel(callback, session)

# 4. Изменение текста автоответчика
@router.callback_query(F.data.startswith("edit_text_"))
async def start_edit_text(callback: CallbackQuery, state: FSMContext):
    acc_id = int(callback.data.split("_")[2])
    await state.update_data(acc_id=acc_id)
    
    await callback.message.answer("📝 Введите новый текст автоответчика:")
    await state.set_state(SettingsSG.waiting_for_text)
    await callback.answer()

@router.message(SettingsSG.waiting_for_text)
async def save_text(message: Message, state: FSMContext, session: AsyncSession):
    data = await state.get_data()
    acc_id = data['acc_id']
    new_text = message.text
    
    await update_account_settings(session, acc_id, text=new_text)
    await message.answer("✅ Текст успешно обновлён!")
    await state.clear()

# ═══════════════════════════════════════════════════════════════════
#                       ВОЗВРАТ К МЕНЮ НАСТРОЕК
# ═══════════════════════════════════════════════════════════════════

@router.callback_query(F.data == "back_to_settings")
async def back_to_settings(callback: CallbackQuery, session: AsyncSession):
    """Возврат к главному меню настроек"""
    accounts = await get_accounts(session, user_id=callback.from_user.id)
    
    if not accounts:
        await callback.answer("❌ Нет аккаунтов", show_alert=True)
        return
    
    text = "<b>⚙️ Настройки аккаунтов</b>\n\nКакой аккаунт вы хотите настроить?"
    
    buttons = []
    for acc in accounts:
        buttons.append([InlineKeyboardButton(text=f"🔧 {acc.name}", callback_data=f"set_acc_{acc.id}")])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()
