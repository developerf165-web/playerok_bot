"""
ШАГ 3: Ввод кода верификации и сохранение аккаунта
Главный файл, объединяющий все подшаги
"""
import logging
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from bot.utils.browser_manager import active_browsers, close_session
from bot.handlers.account_steps.step3_1_code_input import enter_verification_code
from bot.handlers.account_steps.step3_2_get_username import get_username_from_profile
from bot.handlers.account_steps.step3_3_save_account import save_cookies_and_account


async def process_verification_code_and_save(
    message: Message, 
    state: FSMContext, 
    session: AsyncSession
):
    """
    Обработка кода верификации и сохранение аккаунта
    
    Полный процесс:
    1. Получение данных из state
    2. Ввод кода на сайте
    3. Получение логина из профиля
    4. Сохранение cookies
    5. Добавление аккаунта в БД
    6. Закрытие браузера
    
    Args:
        message: Сообщение с кодом от пользователя
        state: FSM состояние
        session: Сессия БД
    """
    code = message.text.strip()
    user_id = message.from_user.id
    
    # Получаем сессию браузера
    if user_id not in active_browsers:
        logging.error(f"[Step 3] ❌ Сессия браузера не найдена для {user_id}")
        await message.answer("❌ Сессия браузера потеряна. Начните заново с /start")
        return
    
    browser_session = active_browsers[user_id]
    page = browser_session['page']
    browser_mgr = browser_session.get('mgr') 
    
    # Safe logging wrapper
    def log(message, level="info"):
        if browser_mgr:
            browser_mgr.debug.log_step(message, level=level)
        else:
            print(f"[{level.upper()}] {message}")
    
    log(f"📝 ШАГ 3: Получен код верификации: {code}")
    
    # Получаем данные из state
    data = await state.get_data()
    email = data.get('email', 'unknown')
    proxy_id = data.get('proxy_id')
    
    log(f"📧 Email из state: {email}")
    
    msg = await message.answer("⏳ Ввожу код...")
    
    try:
        # ═══════════════════════════════════════════════════════════
        #  ПОДШАГ 3.1: ВВОД КОДА
        # ═══════════════════════════════════════════════════════════
        
        success, error = await enter_verification_code(page, code, browser_mgr)
        
        if not success:
            log(f"❌ Не удалось ввести код: {error}", level="error")
            await msg.edit_text(f"❌ Ошибка при вводе кода:\n{error}")
            return
        
        # ═══════════════════════════════════════════════════════════
        #  ПОДШАГ 3.2: ПОЛУЧЕНИЕ ЛОГИНА
        # ═══════════════════════════════════════════════════════════
        
        await msg.edit_text("⏳ Получаю данные профиля...")
        
        success, username = await get_username_from_profile(page)
        
        if not success:
            log(f"❌ Не удалось получить логин: {username}", level="error")
            await msg.edit_text(f"❌ Ошибка:\n{username}")
            return
        
        print(f"[Step 3] ✅ Логин получен: {username}")
        
        # ═══════════════════════════════════════════════════════════
        #  ПОДШАГ 3.3: СОХРАНЕНИЕ АККАУНТА
        # ═══════════════════════════════════════════════════════════
        
        await msg.edit_text("⏳ Сохраняю аккаунт...")
        
        success, result_message = await save_cookies_and_account(
            page=page,
            session=session,
            user_id=user_id,
            username=username,
            email=email,
            proxy_id=proxy_id
        )
        
        if not success:
            print(f"[Step 3] ❌ Ошибка при сохранении")
            await msg.edit_text(result_message)
            return
        
        # ═══════════════════════════════════════════════════════════
        #  ФИНАЛ: УСПЕХ!
        # ═══════════════════════════════════════════════════════════
        
        print(f"\n[Step 3] {'='*60}")
        print(f"[Step 3] 🎉 ШАГ 3 ЗАВЕРШЕН УСПЕШНО!")
        print(f"[Step 3] {'='*60}")
        print(f"[Step 3] 👤 Аккаунт: {username}")
        print(f"[Step 3] 📧 Email: {email}")
        print(f"[Step 3] 🟢 Статус: Активен")
        
        await msg.edit_text(result_message, parse_mode="HTML")
        
        # Очищаем state
        await state.clear()
        print(f"[Step 3] 🧹 State очищен")
        
    except Exception as e:
        print(f"\n[Step 3] ❌ КРИТИЧЕСКАЯ ОШИБКА!")
        print(f"[Step 3]    └─ Тип: {type(e).__name__}")
        print(f"[Step 3]    └─ Детали: {str(e)}")
        
        import traceback
        traceback.print_exc()
        
        await msg.edit_text(f"❌ Произошла ошибка:\n{str(e)[:200]}")
    
    finally:
        # Закрываем браузер
        print(f"\n[Step 3] 🔄 Закрываю браузер...")
        await close_session(user_id)
        print(f"[Step 3] ✅ Браузер закрыт\n")
