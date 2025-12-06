"""
Роутер для управления чатами Playerok
Позволяет просматривать и отвечать на сообщения вручную
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.requests import get_accounts
from bot.states import ChatsSG
from bot.utils.debug_logger import log_info, log_error

router = Router()


# ═══════════════════════════════════════════════════════════════════
#                       ГЛАВНОЕ МЕНЮ ЧАТОВ
# ═══════════════════════════════════════════════════════════════════

@router.message(F.text == "💬 Чаты")
async def show_chats_menu(message: Message, session: AsyncSession):
    """Показ меню выбора аккаунта для просмотра чатов"""
    user_id = message.from_user.id
    log_info(f"Пользователь {user_id} открыл меню чатов")
    
    try:
        accounts = await get_accounts(session, user_id=user_id)
    except Exception as e:
        log_error(f"Ошибка при получении аккаунтов: {e}")
        await message.answer(f"❌ Ошибка: {e}")
        return
    
    if not accounts:
        await message.answer(
            "❌ <b>У вас нет аккаунтов!</b>\n\n"
            "Сначала добавьте аккаунт:\n"
            "🔑 <b>Мои аккаунты</b> → ➕ Добавить аккаунт",
            parse_mode="HTML"
        )
        return
    
    text = "<b>💬 Управление чатами</b>\n\nВыберите аккаунт для просмотра чатов:"
    
    # Создаем кнопки для каждого аккаунта
    buttons = []
    for acc in accounts:
        status = "🟢" if acc.is_active else "🔴"
        buttons.append([
            InlineKeyboardButton(
                text=f"{status} {acc.name}",
                callback_data=f"chats_acc_{acc.id}"
            )
        ])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer(text, reply_markup=kb, parse_mode="HTML")


# ═══════════════════════════════════════════════════════════════════
#                       ВЫБОР АККАУНТА И ПРОСМОТР ЧАТОВ
# ═══════════════════════════════════════════════════════════════════

@router.callback_query(F.data.startswith("chats_acc_"))
async def show_account_chats(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    """
    Показ информации о чатах для выбранного аккаунта
    """
    account_id = int(callback.data.split("_")[2])
    
    try:
        from bot.database.requests import get_account_by_id
        account = await get_account_by_id(session, account_id)
        
        if not account:
            await callback.answer("❌ Аккаунт не найден", show_alert=True)
            return
        
        if not account.is_active:
            await callback.answer("❌ Аккаунт неактивен", show_alert=True)
            return
        
        # Сохраняем выбранный аккаунт в state
        await state.update_data(selected_account_id=account_id)
        
        # Проверяем статус автоответчика
        auto_reply_status = "🟢 Включен" if account.auto_reply_enabled else "🔴 Выключен"
        
        # Показываем информацию о чатах и автоответчике
        text = (
            f"<b>💬 Чаты аккаунта: {account.name}</b>\n\n"
            f"<b>Информация:</b>\n"
            f"• Статус: {'🟢 Активен' if account.is_active else '🔴 Неактивен'}\n"
            f"• Автоответчик: {auto_reply_status}\n"
        )
        
        if account.auto_reply_enabled and account.welcome_text:
            text += (
                f"\n<b>📝 Текст автоответчика:</b>\n"
                f"<i>{account.welcome_text}</i>\n"
            )
        
        text += (
            f"\n<b>ℹ️ Как работает:</b>\n"
            f"• Бот автоматически проверяет новые сообщения каждые 60 секунд\n"
            f"• При получении нового сообщения отправляется текст приветствия\n"
            f"• Отвечает только один раз на каждый диалог\n\n"
            f"<b>⚙️ Управление:</b>\n"
            f"Для настройки автоответчика используйте раздел\n"
            f"<b>⚙️ Настройки</b> → Выберите аккаунт"
        )
        
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Обновить информацию", callback_data=f"chats_acc_{account_id}")],
            [InlineKeyboardButton(text="⚙️ Перейти в настройки", callback_data="go_to_settings")],
            [InlineKeyboardButton(text="🔙 Назад к аккаунтам", callback_data="chats_back")]
        ])
        
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
        await callback.answer()
        
    except Exception as e:
        log_error(f"Ошибка при показе чатов: {e}")
        await callback.answer("❌ Ошибка", show_alert=True)


@router.callback_query(F.data == "go_to_settings")
async def redirect_to_settings(callback: CallbackQuery):
    """Подсказка для перехода в настройки"""
    await callback.answer(
        "Используйте кнопку '⚙️ Настройки' в главном меню для настройки автоответчика",
        show_alert=True
    )


@router.callback_query(F.data == "chats_back")
async def back_to_accounts_list(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    """Возврат к списку аккаунтов"""
    await state.clear()
    
    # Показываем меню выбора аккаунта
    user_id = callback.from_user.id
    accounts = await get_accounts(session, user_id=user_id)
    
    text = "<b>💬 Управление чатами</b>\n\nВыберите аккаунт для просмотра чатов:"
    
    buttons = []
    for acc in accounts:
        status = "🟢" if acc.is_active else "🔴"
        buttons.append([
            InlineKeyboardButton(
                text=f"{status} {acc.name}",
                callback_data=f"chats_acc_{acc.id}"
            )
        ])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()



