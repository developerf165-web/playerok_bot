"""
Главный handler для работы с аккаунтами
Этот файл управляет всей логикой работы с пользователем
"""
import json
import asyncio
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

# Импорт наших модулей
from bot.states import AddAccountSG
from bot.database.requests import add_account, get_accounts
from bot.utils.debug_logger import DebugLogger, log_info, log_error
from bot.utils.browser_manager import BrowserManager, active_browsers, close_session
from bot.utils.playerok_auth import PlayerokAuthenticator

router = Router()


# ═══════════════════════════════════════════════════════════════════
#                       ПОКАЗ АККАУНТОВ
# ═══════════════════════════════════════════════════════════════════

@router.message(F.text == "🔑 Мои аккаунты")
async def show_accounts(message: Message, session: AsyncSession):
    """Показ списка существующих аккаунтов"""
    
    user_id = message.from_user.id
    log_info(f"Пользователь {user_id} открыл список аккаунтов")
    
    try:
        accounts = await get_accounts(session)
    except Exception as e:
        log_error(f"Ошибка при получении аккаунтов: {e}")
        await message.answer(f"❌ Ошибка при получении аккаунтов: {e}")
        return
    
    text = "<b>📋 Ваши аккаунты:</b>\n\n"
    if not accounts:
        text += "Список пуст."
    else:
        for acc in accounts:
            status = "🟢 Active" if getattr(acc, 'is_active', False) else "🔴 Disabled"
            acc_name = getattr(acc, 'name', 'N/A')
            acc_id = getattr(acc, 'id', 'N/A')
            text += f"{status} <b>{acc_name}</b> (ID: {acc_id})\n"
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить аккаунт", callback_data="add_acc")]
    ])
    
    await message.answer(text, reply_markup=kb, parse_mode="HTML")


# ═══════════════════════════════════════════════════════════════════
#                    ШАГ 1: ЗАПРОС ИМЕНИ
# ═══════════════════════════════════════════════════════════════════

@router.callback_query(F.data == "add_acc")
async def start_add_account(callback: CallbackQuery, state: FSMContext):
    """Начало процесса добавления аккаунта"""
    
    user_id = callback.from_user.id
    log_info(f"Пользователь {user_id} начал процесс добавления аккаунта")
    
    await callback.message.answer(
        "Введите название для аккаунта (например: Main):",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(AddAccountSG.waiting_for_name)
    await callback.answer()


@router.message(AddAccountSG.waiting_for_name)
async def process_account_name(message: Message, state: FSMContext):
    """Прием имени аккаунта и запрос email"""
    
    account_name = message.text.strip()
    user_id = message.from_user.id
    
    log_info(f"Пользователь {user_id} ввел имя аккаунта: {account_name}")
    
    await state.update_data(name=account_name)
    await message.answer(
        "Теперь введите <b>Email</b> (Gmail), который привязан к Playerok:",
        parse_mode="HTML"
    )
    await state.set_state(AddAccountSG.waiting_for_email)


# ═══════════════════════════════════════════════════════════════════
#                   ШАГ 2: ВВОД EMAIL
# ═══════════════════════════════════════════════════════════════════

@router.message(AddAccountSG.waiting_for_email)
async def process_email(message: Message, state: FSMContext):
    """
    Прием email, открытие браузера и ввод email на Playerok
    """
    
    email = message.text.strip()
    user_id = message.from_user.id
    
    log_info(f"Пользователь {user_id} ввел email: {email}")
    
    # Если есть старая сессия, закрываем ее
    if user_id in active_browsers:
        log_info(f"Закрытие старой сессии пользователя {user_id}")
        await close_session(user_id)
    
    # Создание DebugLogger для этой сессии
    debug = DebugLogger(user_id=user_id, session_name="add_account")
    
    # Сообщение ожидания
    progress_msg = await message.answer("⏳ Открываю браузер и перехожу на Playerok...")
    
    # Создание BrowserManager
    browser_mgr = BrowserManager(user_id=user_id, debug_logger=debug)
    
    try:
        # ─────────────────────────────────────────────────────────────
        # 1. ОТКРЫТИЕ БРАУЗЕРА
        # ─────────────────────────────────────────────────────────────
        page = await browser_mgr.launch_browser(headless=False)  # False чтобы видеть
        
        await progress_msg.edit_text("⏳ Браузер открыт. Переход на Playerok...")
        
        # ─────────────────────────────────────────────────────────────
        # 2. ПЕРЕХОД НА СТРАНИЦУ ВХОДА
        # ─────────────────────────────────────────────────────────────
        auth_success = await browser_mgr.navigate_to(PlayerokAuthenticator.AUTH_URL)
        
        if not auth_success:
            raise Exception("Не могу перейти на страницу Playerok")
        
        await progress_msg.edit_text("⏳ Страница загружена. Ввод email...")
        
        # ─────────────────────────────────────────────────────────────
        # 3. ВВОД EMAIL
        # ─────────────────────────────────────────────────────────────
        authenticator = PlayerokAuthenticator(page=page, debug=debug)
        
        email_success, error_msg = await authenticator.enter_email(email)
        
        if not email_success:
            # Если есть ошибка
            await progress_msg.edit_text(
                f"❌ <b>Ошибка при вводе email:</b>\n\n"
                f"{error_msg}\n\n"
                f"<i>Подробности в логах: bot/logs/debug.log</i>\n"
                f"<i>Screenshots: bot/logs/screenshots/</i>",
                parse_mode="HTML"
            )
            raise Exception(error_msg)
        
        # ─────────────────────────────────────────────────────────────
        # 4. УСПЕХ - ОЖИДАНИЕ КОДА
        # ─────────────────────────────────────────────────────────────
        await progress_msg.edit_text(
            f"✅ <b>Email введен!</b>\n\n"
            f"📧 Проверьте почту <b>{email}</b>\n"
            f"🔐 Отправьте мне <b>6-значный код подтверждения</b>",
            parse_mode="HTML"
        )
        
        # Сохранение email в state
        await state.update_data(email=email)
        await state.set_state(AddAccountSG.waiting_for_code)
        
        debug.log_step("✅ Email успешно введен, ожидание кода...")
    
    except Exception as e:
        # Ошибка - очистка
        debug.log_error(e, "process_email")
        await browser_mgr.cleanup()
        await state.clear()
        
        log_error(f"Ошибка для пользователя {user_id}: {e}")


# ═══════════════════════════════════════════════════════════════════
#                   ШАГ 3: ВВОД КОДА
# ═══════════════════════════════════════════════════════════════════

@router.message(AddAccountSG.waiting_for_code)
async def process_verification_code(message: Message, state: FSMContext, session: AsyncSession):
    """
    Прием кода подтверждения, вход и сохранение в базу
    """
    
    code = message.text.strip()
    user_id = message.from_user.id
    
    log_info(f"Пользователь {user_id} ввел код подтверждения: {code}")
    
    # Проверка: существует ли сессия?
    if user_id not in active_browsers:
        await message.answer("❌ Сессия истекла. Попробуйте снова с начала.")
        await state.clear()
        return
    
    # Получение сессии
    browser_session = active_browsers[user_id]
    page = browser_session['page']
    debug: DebugLogger = browser_session['debug']
    
    progress_msg = await message.answer("⏳ Проверяю код и вхожу в аккаунт...")
    
    try:
        # ─────────────────────────────────────────────────────────────
        # 1. ВВОД КОДА
        # ─────────────────────────────────────────────────────────────
        authenticator = PlayerokAuthenticator(page=page, debug=debug)
        
        code_success, error_msg = await authenticator.enter_verification_code(code)
        
        if not code_success:
            await progress_msg.edit_text(
                f"❌ <b>Ошибка:</b> {error_msg}\n\n"
                f"<i>Проверьте логи: bot/logs/debug.log</i>",
                parse_mode="HTML"
            )
            return
        
        # ─────────────────────────────────────────────────────────────
        # 2. ПОЛУЧЕНИЕ COOKIES
        # ─────────────────────────────────────────────────────────────
        await progress_msg.edit_text("⏳ Вход выполнен! Сохраняю данные...")
        
        cookies = await authenticator.get_cookies()
        cookies_json = json.dumps(cookies)
        
        # ─────────────────────────────────────────────────────────────
        # 3. СОХРАНЕНИЕ В БАЗУ ДАННЫХ
        # ─────────────────────────────────────────────────────────────
        data = await state.get_data()
        account_name = data['name']
        
        await add_account(
            session,
            user_id=user_id,
            name=account_name,
            cookies=cookies_json
        )
        
        debug.log_step("✅ Аккаунт сохранен в базу данных")
        
        # ─────────────────────────────────────────────────────────────
        # 4. СООБЩЕНИЕ ОБ УСПЕХЕ
        # ─────────────────────────────────────────────────────────────
        await progress_msg.edit_text(
            f"🎉 <b>Успех!</b>\n\n"
            f"Аккаунт <b>{account_name}</b> успешно добавлен!\n"
            f"✅ Cookies сохранены\n"
            f"✅ Готов к работе\n\n"
            f"<i>Логи сессии: bot/logs/debug.log</i>",
            parse_mode="HTML"
        )
        
        log_info(f"✅ Пользователь {user_id} успешно добавил аккаунт: {account_name}")
    
    except Exception as e:
        debug.log_error(e, "process_verification_code")
        await progress_msg.edit_text(
            f"❌ Ошибка при сохранении: {str(e)}\n\n"
            f"<i>Подробности в логах</i>"
        )
        log_error(f"Ошибка для пользователя {user_id}: {e}")
    
    finally:
        # ─────────────────────────────────────────────────────────────
        # 5. ОЧИСТКА РЕСУРСОВ
        # ─────────────────────────────────────────────────────────────
        await close_session(user_id)
        await state.clear()
        debug.close()