"""
Шаг 3: Ввод кода верификации и сохранение аккаунта
"""
import json
import asyncio
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.requests import add_account, get_accounts
from bot.utils.browser_manager import active_browsers, close_session
from bot.utils.playerok_auth import PlayerokAuthenticator
from bot.utils.playerok_profile import PlayerokProfile
from bot.utils.debug_logger import log_info
from bot.services.proxy_selector import assign_proxy_to_account


async def process_verification_code_and_save(
    message: Message, 
    state: FSMContext, 
    session: AsyncSession
):
    """
    Обработка кода верификации и сохранение аккаунта
    
    Этапы:
    1. Ввод кода на сайте
    2. Ожидание загрузки профиля
    3. Получение логина с сайта
    4. Сохранение cookies
    5. Добавление аккаунта в БД
    6. Привязка прокси (если был использован)
    """
    code = message.text.strip()
    user_id = message.from_user.id
    
    if user_id not in active_browsers:
        await message.answer("❌ Сессия браузера потеряна. Начните заново.")
        return
    
    browser_session = active_browsers[user_id]
    page = browser_session['page']
    debug = browser_session['debug']
    
    msg = await message.answer("⏳ Ввожу код...")
    
    try:
        # 1. Ввод кода верификации
        authenticator = PlayerokAuthenticator(page=page, debug=debug)
        success, err = await authenticator.enter_verification_code(code)
        
        if not success:
            await msg.edit_text(f"❌ Не удалось ввести код: {err}")
            return
            
        await msg.edit_text("✅ Код введен! Ждем загрузки профиля...")
        await asyncio.sleep(5)
        
        # 2. Получение логина с сайта
        profile_reader = PlayerokProfile(page=page, debug=debug)
        success, username = await profile_reader.get_username()
        
        if not success:
            # Если логин не найден - используем fallback
            username = f"user_{user_id}"
            debug.log_warning(f"Логин не найден, используется: {username}")
        
        # 3. Сохранение cookies
        cookies = await page.context.cookies()
        
        # 4. Добавление аккаунта в БД
        new_account = await add_account(
            session=session,
            user_id=user_id,
            name=username,
            cookie=json.dumps(cookies)
        )
        
        # 5. Привязка прокси (если был использован)
        data = await state.get_data()
        proxy_id = data.get("proxy_id")
        
        if proxy_id:
            await assign_proxy_to_account(session, new_account.id, proxy_id)
            log_info(f"Аккаунт {username} привязан к прокси ID {proxy_id}")
        
        await msg.edit_text(
            f"🎉 Аккаунт <b>{username}</b> успешно добавлен!",
            parse_mode="HTML"
        )
        
        log_info(f"Аккаунт {username} сохранен для пользователя {user_id}")
        
    except Exception as e:
        await msg.edit_text(f"❌ Ошибка: {e}")
        debug.log_error(e, "save_code")
    finally:
        await close_session(user_id)
        await state.clear()
