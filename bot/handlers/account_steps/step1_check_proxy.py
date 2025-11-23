"""
Шаг 1: Проверка наличия прокси перед добавлением аккаунта
"""
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from bot.states import AddAccountSG
from bot.services.proxy_selector import check_proxy_required, get_user_proxy


async def start_add_account_with_proxy_check(
    callback: CallbackQuery, 
    state: FSMContext, 
    session: AsyncSession
):
    """
    Начало добавления аккаунта - проверка наличия прокси
    
    Логика:
    1. Если REQUIRE_PROXY = False → сразу запрашиваем email
    2. Если REQUIRE_PROXY = True → проверяем наличие прокси
       - Нет прокси → ошибка, просим добавить
       - Есть прокси → сохраняем в state и запрашиваем email
    """
    user_id = callback.from_user.id
    
    # Проверяем, требуется ли прокси
    proxy_required = await check_proxy_required()
    
    if proxy_required:
        # Режим С ПРОКСИ - проверяем наличие
        user_proxy = await get_user_proxy(session, user_id)
        
        if not user_proxy:
            # Прокси нет - показываем ошибку
            await callback.message.answer(
                "❌ <b>У вас нет активного прокси!</b>\n\n"
                "Для добавления аккаунта сначала добавьте прокси:\n"
                "🌐 <b>Мои прокси</b> → ➕ Добавить прокси\n\n"
                "<i>Прокси нужен для защиты от блокировок Playerok</i>",
                parse_mode="HTML"
            )
            await callback.answer()
            return
        
        # Сохраняем данные прокси в state
        await state.update_data(
            proxy_id=user_proxy.id,
            proxy_string=user_proxy.ip_port,
            proxy_auth=user_proxy.auth
        )
        
        # Уведомляем о прокси
        await callback.message.answer(
            f"✅ <b>Используется прокси:</b> {user_proxy.ip_port}\n\n"
            f"Введите <b>Email</b> (Gmail), который привязан к Playerok:",
            parse_mode="HTML"
        )
    else:
        # Режим БЕЗ ПРОКСИ - сразу просим email
        await callback.message.answer(
            "Введите <b>Email</b> (Gmail), который привязан к Playerok:",
            parse_mode="HTML"
        )
    
    # Переходим к следующему шагу
    await state.set_state(AddAccountSG.waiting_for_email)
    await callback.answer()
