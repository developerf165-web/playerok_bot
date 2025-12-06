"""
Модуль управления аккаунтами Playerok
Все шаги добавления аккаунта разбиты на отдельные файлы
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.requests import get_accounts
from bot.utils.debug_logger import log_info, log_error
from bot.handlers.account_steps.step1_check_proxy import start_add_account_with_proxy_check
from bot.handlers.account_steps.step2_enter_email import process_email_and_send_code
from bot.handlers.account_steps.step3_verify_code import process_verification_code_and_save
from bot.states import AddAccountSG

router = Router()

# ═══════════════════════════════════════════════════════════════════
#                       ПОКАЗ СПИСКА АККАУНТОВ
# ═══════════════════════════════════════════════════════════════════

@router.message(F.text == "🔑 Мои аккаунты")
async def show_accounts(message: Message, session: AsyncSession):
    """Отображение списка аккаунтов пользователя"""
    user_id = message.from_user.id
    log_info(f"Пользователь {user_id} открыл список аккаунтов")
    
    try:
        accounts = await get_accounts(session, user_id=user_id)
    except Exception as e:
        log_error(f"Ошибка при получении аккаунтов: {e}")
        await message.answer(f"❌ Ошибка при загрузке аккаунтов: {e}")
        return
    
    if not accounts:
        text = (
            "<b>🔑 Мои аккаунты</b>\n\n"
            "📭 У вас пока нет аккаунтов.\n\n"
            "Добавьте аккаунт Playerok, чтобы начать работу с ботом."
        )
    else:
        text = "<b>📋 Ваши аккаунты:</b>\n\n"
        for acc in accounts:
            status = "🟢 Активен" if acc.is_active else "🔴 Отключен"
            proxy_info = f"🌐 Прокси: {acc.proxy.ip_port}" if acc.proxy else "⚠️ Без прокси"
            text += f"{status} <b>{acc.name}</b>\n{proxy_info}\n\n"
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить аккаунт", callback_data="add_acc")]
    ])
    await message.answer(text, reply_markup=kb, parse_mode="HTML")


# ═══════════════════════════════════════════════════════════════════
#                       ДОБАВЛЕНИЕ АККАУНТА (3 ШАГА)
# ═══════════════════════════════════════════════════════════════════

@router.callback_query(F.data == "add_acc")
async def handle_add_account_callback(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    """
    Шаг 1: Проверка прокси и запрос email
    Делегируется в step1_check_proxy.py
    """
    await start_add_account_with_proxy_check(callback, state, session)


@router.message(AddAccountSG.waiting_for_email)
async def handle_email_input(message: Message, state: FSMContext):
    """
    Шаг 2: Ввод email и отправка кода
    Делегируется в step2_enter_email.py
    """
    await process_email_and_send_code(message, state)


@router.message(AddAccountSG.waiting_for_code)
async def handle_code_input(message: Message, state: FSMContext, session: AsyncSession):
    """
    Шаг 3: Ввод кода и сохранение
    Делегируется в step3_verify_code.py
    """
    await process_verification_code_and_save(message, state, session)

__all__ = ['router']
