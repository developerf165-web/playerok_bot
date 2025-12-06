"""
Роутер для управления прокси
Улучшенная версия с фильтрацией по пользователю
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from bot.states import AddProxySG
from bot.database.requests import add_proxy, get_proxies, delete_proxy, get_accounts
from bot.utils.debug_logger import log_info, log_error

router = Router()


# ═══════════════════════════════════════════════════════════════════
#                       ГЛАВНОЕ МЕНЮ ПРОКСИ
# ═══════════════════════════════════════════════════════════════════

@router.message(F.text == "🌐 Мои прокси")
async def show_proxies(message: Message, session: AsyncSession):
    """Показ списка прокси пользователя"""
    user_id = message.from_user.id
    log_info(f"Пользователь {user_id} открыл прокси")
    
    try:
        # Получаем прокси пользователя (через его аккаунты)
        user_proxies = await get_proxies(session, user_id=user_id)
        
        # Также получаем все активные прокси для статистики
        all_proxies = await get_proxies(session, is_active=True)
        
        text = (
            "<b>🌐 Управление прокси</b>\n\n"
            "Прокси нужны, чтобы Playerok не блокировал аккаунты.\n\n"
        )
        
        if not user_proxies and not all_proxies:
            text += "📭 <i>Список прокси пуст.</i>\n\nДобавьте прокси для защиты аккаунтов."
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="➕ Добавить прокси", callback_data="add_proxy_btn")]
            ])
        else:
            # Показываем прокси пользователя
            if user_proxies:
                text += f"<b>📋 Ваши прокси ({len(user_proxies)}):</b>\n\n"
                accounts = await get_accounts(session, user_id=user_id)
                
                for p in user_proxies:
                    # Проверяем, используется ли прокси
                    used_by = [acc.name for acc in accounts if acc.proxy_id == p.id]
                    status = "🟢 Используется" if used_by else "⚪ Свободен"
                    
                    if used_by:
                        text += f"{status} <b>{p.ip_port}</b>\n"
                        text += f"   └─ Аккаунты: {', '.join(used_by)}\n"
                    else:
                        text += f"{status} <b>{p.ip_port}</b>\n"
                    text += "\n"
            else:
                text += (
                    "📭 <i>У вас нет прокси, привязанных к аккаунтам.</i>\n\n"
                    "Добавьте прокси и привяжите его к аккаунту при добавлении.\n\n"
                )
            
            # Показываем общую статистику
            text += f"📊 Всего активных прокси в системе: <b>{len(all_proxies)}</b>\n"
            
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="➕ Добавить прокси", callback_data="add_proxy_btn")],
            ])
            
            # Кнопка удаления только если есть прокси пользователя
            if user_proxies:
                kb.inline_keyboard.append([InlineKeyboardButton(text="🗑 Удалить прокси", callback_data="del_proxy_btn")])
        
        await message.answer(text, reply_markup=kb, parse_mode="HTML")
        
    except Exception as e:
        log_error(f"Ошибка при показе прокси: {e}")
        await message.answer(f"❌ Ошибка: {e}")


# ═══════════════════════════════════════════════════════════════════
#                       ДОБАВЛЕНИЕ ПРОКСИ
# ═══════════════════════════════════════════════════════════════════

@router.callback_query(F.data == "add_proxy_btn")
async def start_add_proxy(callback: CallbackQuery, state: FSMContext):
    """Начало добавления прокси"""
    await callback.message.answer(
        "📥 <b>Добавление прокси</b>\n\n"
        "Отправьте прокси в одном из форматов:\n\n"
        "• <code>ip:port:user:pass</code> (с авторизацией)\n"
        "• <code>ip:port</code> (без авторизации)\n\n"
        "<i>Пример: 192.168.1.1:8080:myuser:mypass</i>",
        parse_mode="HTML"
    )
    await state.set_state(AddProxySG.waiting_for_proxy)
    await callback.answer()


@router.message(AddProxySG.waiting_for_proxy)
async def process_add_proxy(message: Message, state: FSMContext, session: AsyncSession):
    """Обработка добавления прокси"""
    proxy_data = message.text.strip()
    user_id = message.from_user.id
    
    # Валидация формата
    if ":" not in proxy_data:
        await message.answer(
            "❌ <b>Неверный формат!</b>\n\n"
            "Используйте формат:\n"
            "• <code>ip:port:user:pass</code>\n"
            "• <code>ip:port</code>",
            parse_mode="HTML"
        )
        return
    
    try:
        # Парсинг данных прокси
        parts = proxy_data.split(":")
        ip_port = f"{parts[0]}:{parts[1]}"
        auth = f"{parts[2]}:{parts[3]}" if len(parts) >= 4 else None
        
        # Добавление прокси
        await add_proxy(session, ip_port, auth, user_id=user_id)
        
        await message.answer(
            f"✅ <b>Прокси добавлен!</b>\n\n"
            f"🌐 <code>{ip_port}</code>\n"
            f"{'🔐 С авторизацией' if auth else '🔓 Без авторизации'}",
            parse_mode="HTML"
        )
        
    except Exception as e:
        log_error(f"Ошибка при добавлении прокси: {e}")
        if "unique" in str(e).lower() or "duplicate" in str(e).lower():
            await message.answer("❌ Этот прокси уже существует в базе!")
        else:
            await message.answer(f"❌ Ошибка базы данных: {e}")
    
    await state.clear()


# ═══════════════════════════════════════════════════════════════════
#                       УДАЛЕНИЕ ПРОКСИ
# ═══════════════════════════════════════════════════════════════════

@router.callback_query(F.data == "del_proxy_btn")
async def start_del_proxy(callback: CallbackQuery, session: AsyncSession):
    """Меню удаления прокси"""
    user_id = callback.from_user.id
    
    # Получаем прокси пользователя
    proxies = await get_proxies(session, user_id=user_id)
    
    if not proxies:
        await callback.answer("Нет прокси для удаления", show_alert=True)
        return
    
    text = "<b>🗑 Удаление прокси</b>\n\nВыберите прокси для удаления:"
    
    # Создаем кнопки для каждого прокси
    buttons = []
    for p in proxies:
        # Проверяем, используется ли прокси
        accounts = await get_accounts(session, user_id=user_id)
        used_by = [acc.name for acc in accounts if acc.proxy_id == p.id]
        
        if used_by:
            text_info = f"⚠️ {p.ip_port} (используется)"
        else:
            text_info = f"❌ {p.ip_port}"
        
        buttons.append([InlineKeyboardButton(text=text_info, callback_data=f"del_pxy_{p.id}")])
    
    buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="cancel_del")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("del_pxy_"))
async def process_del_proxy(callback: CallbackQuery, session: AsyncSession):
    """Удаление прокси"""
    user_id = callback.from_user.id
    proxy_id = int(callback.data.split("_")[2])
    
    try:
        # Проверяем, используется ли прокси
        accounts = await get_accounts(session, user_id=user_id)
        used_accounts = [acc for acc in accounts if acc.proxy_id == proxy_id]
        
        if used_accounts:
            account_names = ", ".join([acc.name for acc in used_accounts])
            await callback.answer(
                f"⚠️ Прокси используется аккаунтами: {account_names}\n"
                f"Сначала отвяжите прокси от аккаунтов!",
                show_alert=True
            )
            return
        
        # Удаляем прокси
        await delete_proxy(session, proxy_id)
        await callback.answer("✅ Прокси удален!", show_alert=True)
        
        # Возвращаемся к меню
        await show_proxies(callback.message, session)
        
    except Exception as e:
        log_error(f"Ошибка при удалении прокси: {e}")
        await callback.answer("❌ Ошибка при удалении", show_alert=True)


@router.callback_query(F.data == "cancel_del")
async def cancel_delete(callback: CallbackQuery, session: AsyncSession):
    """Отмена удаления - возврат к меню"""
    await show_proxies(callback.message, session)
    await callback.answer()
