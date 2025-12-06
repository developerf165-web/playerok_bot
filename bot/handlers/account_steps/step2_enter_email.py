"""
ШАГ 2: Ввод email и отправка кода верификации
Главный файл, объединяющий все подшаги
"""
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from bot.states import AddAccountSG
from bot.utils.browser_manager import active_browsers, close_session
from bot.handlers.account_steps.step2_1_browser_launch import launch_browser_and_navigate
from bot.handlers.account_steps.step2_2_email_input import fill_email_field
from bot.handlers.account_steps.step2_3_submit_click import click_submit_button
from bot.utils.stealth import human_type, smart_click  # Нав: Модулҳои алоҳида


async def process_email_and_send_code(message: Message, state: FSMContext):
    """
    Обработка введенного email и отправка кода верификации
    
    Полный процесс:
    1. Получение данных из state (email, прокси)
    2. Запуск браузера и переход на Playerok
    3. Ввод email
    4. Нажатие кнопки отправки
    5. Ожидание кода
    
    Args:
        message: Сообщение с email от пользователя
        state: FSM состояние
    """
    print(f"\n{'#'*60}")
    print(f"# ШАГ 2: ВВОД EMAIL И ОТПРАВКА КОДА")
    print(f"{'#'*60}\n")
    
    email = message.text.strip()
    user_id = message.from_user.id
    
    print(f"[Step 2] 📧 Email пользователя: {email}")
    print(f"[Step 2] 👤 User ID: {user_id}")
    
    # Закрываем старую сессию если есть
    if user_id in active_browsers:
        print(f"[Step 2] 🔄 Закрываю предыдущую сессию браузера...")
        await close_session(user_id)
    
    # Получаем данные прокси из state (если есть)
    data = await state.get_data()
    proxy_string = data.get("proxy_string")
    
    if proxy_string:
        print(f"[Step 2] 🌐 Будет использован прокси: {proxy_string[:20]}...")
    else:
        print(f"[Step 2] 📌 Прокси не будет использован")
    
    # ═══════════════════════════════════════════════════════════════
    #  ПОДШАГ 2.1: ЗАПУСК БРАУЗЕРА
    # ═══════════════════════════════════════════════════════════════
    
    page, browser_mgr, progress_msg = await launch_browser_and_navigate(
        message, 
        user_id, 
        proxy_string
    )
    
    if not page or not browser_mgr:
        print(f"[Step 2] ❌ Не удалось запустить браузер. Прерываю процесс.")
        return
    
    # 🔥 FIX IMPROVED: Проверка на УЖЕ выполненный вход (Persistent Session)
    current_url = page.url
    browser_mgr.debug.log_step(f"🔍 Проверка активной сессии. URL: {current_url}")
    
    # Пробуем найти элементы профиля (самый надежный способ)
    is_logged_in = False
    try:
        # Селекторы, указывающие на авторизованного пользователя
        profile_selectors = [
            "a[href*='/profile/settings']", 
            ".profile-avatar", 
            ".header-user",
            "a[href='/profile/products']"
        ]
        
        for sel in profile_selectors:
            if await page.query_selector(sel):
                is_logged_in = True
                browser_mgr.debug.log_step(f"✅ Найден признак авторизации: {sel}")
                break
                
        # Альтернативная проверка по URL
        if not is_logged_in and ("/profile" in current_url and "auth" not in current_url):
             is_logged_in = True
             browser_mgr.debug.log_step(f"✅ URL указывает на профиль")
             
    except Exception as e:
        browser_mgr.debug.log_error(e, "session_check")

    if is_logged_in:
        browser_mgr.debug.log_step(f"🎉 Обнаружена активная сессия! Пропускаем вход...")
        await progress_msg.edit_text("✅ Вы уже авторизованы! Сохраняю данные...")
        await asyncio.sleep(1)
        
        # Импорт необходимых функций для сохранения
        from bot.database.engine import session_maker
        from bot.handlers.account_steps.step3_2_get_username import get_username_from_profile
        from bot.handlers.account_steps.step3_3_save_account import save_cookies_and_account
        
        # 1. Получаем логин
        success, username = await get_username_from_profile(page)
        if not success:
            username = "Restored_User" # Fallback
            
        # 2. Сохраняем аккаунт
        async with session_maker() as session:
            success, result_msg = await save_cookies_and_account(
                page=page,
                session=session,
                user_id=user_id,
                username=username,
                email=email,
                proxy_id=data.get("proxy_id")
            )
            
        if success:
            await state.clear()
            await close_session(user_id)
            await message.answer(result_msg, parse_mode="HTML")
            return
        else:
            await message.answer(f"⚠️ Ошибка при сохранении восстановленной сессии:\n{result_msg}")
            # Если не вышло сохранить, пробуем стандартный путь (хотя вряд ли поможет)

    # ═══════════════════════════════════════════════════════════════
    #  ПОДШАГ 2.2: ВВОД EMAIL (Если не авторизованы) with STEALTH
    # ═══════════════════════════════════════════════════════════════
    
    browser_mgr.debug.log_step("✍️ Начинаем ввод Email (Stealth Mode)...")
    await progress_msg.edit_text("⏳ Ввожу email (как человек)...")
    
    try:
        # Используем Stealth ввод
        email_selector = "input[name='email']"
        
        # 🛡️ FIX: Обработка перекрывающих модалок (MuiBackdrop)
        # Если есть модалка, которая перекрывает ввод, пробуем её закрыть
        try:
            # Проверяем наличие перекрытия
            if await page.locator(".MuiBackdrop-root").is_visible(timeout=2000):
                browser_mgr.debug.log_step("⚠️ Обнаружена модалка/загрузка (Backdrop). Пытаюсь закрыть...")
                # 1. Пробуем Escape (самый человеческий способ)
                await page.keyboard.press("Escape")
                await asyncio.sleep(1)
                
                # 2. Если не помогло, ждем исчезновения (вдруг это лоадер)
                if await page.locator(".MuiBackdrop-root").is_visible():
                     await page.locator(".MuiBackdrop-root").wait_for(state="hidden", timeout=5000)
        except Exception:
            pass # Игнорируем ошибки при попытке закрыть модалку, главное попробовать

        # Ждем чуть дольше для надежности появления самого поля
        await page.wait_for_selector(email_selector, state="visible", timeout=15000)
        
        # Дополнительная проверка на перекрытие перед кликом
        is_covered = await page.evaluate("""(selector) => {
            const el = document.querySelector(selector);
            if (!el) return false;
            const rect = el.getBoundingClientRect();
            const topEl = document.elementFromPoint(rect.x + rect.width / 2, rect.y + rect.height / 2);
            return topEl !== el && !el.contains(topEl);
        }""", email_selector)

        if is_covered:
             browser_mgr.debug.log_step("⚠️ Поле все еще перекрыто! Пробую кликнуть принудительно (force)...")
             await page.locator(email_selector).click(force=True)
             # После force клика фокус должен быть там, можно печатать
             await page.keyboard.press("Control+A")
             await page.keyboard.press("Backspace")
             for char in email:
                await page.keyboard.type(char)
                await asyncio.sleep(0.05)
        else:
             await human_type(page, email_selector, email)
             
        email_success = True
        browser_mgr.debug.log_step("✅ Email введен")
        
    except Exception as e:
        browser_mgr.debug.log_error(e, "stealth_email_input")
        # Fallback к старому методу если stealth не сработал
        browser_mgr.debug.log_warning("⚠️ Stealth ввод не удался, пробую обычный...")
        email_success = await fill_email_field(page, email)
    
    if not email_success:
        browser_mgr.debug.log_step("❌ Не нашли поле email", level="error")
        await progress_msg.edit_text("❌ Ошибка: не удалось найти поле email (или сайт заблокировал доступ).")
        return
    
    # ═══════════════════════════════════════════════════════════════
    #  ПОДШАГ 2.3: НАЖАТИЕ КНОПКИ with STEALTH
    # ═══════════════════════════════════════════════════════════════
    
    await progress_msg.edit_text("⏳ Нажимаю кнопку отправки...")
    
    try:
        # Используем Smart Click
        submit_selector = "button[type='submit']"
        await smart_click(page, submit_selector)
        submit_success = True
        browser_mgr.debug.log_step("✅ Кнопка нажата (Smart Click)")
    except Exception as e:
        browser_mgr.debug.log_error(e, "stealth_submit")
        submit_success = await click_submit_button(page)
    
    if not submit_success:
        browser_mgr.debug.log_step("⚠️ Не удалось нажать кнопку, пробую продолжить", level="warning")
    
    # ═══════════════════════════════════════════════════════════════
    #  ФИНАЛ: ОЖИДАНИЕ КОДА
    # ═══════════════════════════════════════════════════════════════
    
    browser_mgr.debug.log_step("✅ Шаг 2 завершен. Ждем код.")
    
    print(f"\n[Step 2] {'='*60}")
    print(f"[Step 2] ✅ ШАГ 2 ЗАВЕРШЕН!")
    print(f"[Step 2] {'='*60}")
    print(f"[Step 2] 📧 Email отправлен: {email}")
    print(f"[Step 2] ⏳ Ожидаем код верификации от пользователя...")
    print(f"[Step 2] 🌐 Браузер остается открытым для Шага 3")
    
    # await progress_msg.delete() # Удаляем старое сообщение — Лучше заменим текст на инструкцию
    await progress_msg.edit_text("✅ <b>Введите код, который пришел на почту:</b>", parse_mode="HTML")
    
    # Сохраняем email в state для Шага 3
    await state.update_data(email=email)
    await state.set_state(AddAccountSG.waiting_for_code)
    
    print(f"[Step 2] 💾 Email сохранен в state")
    print(f"[Step 2] 🔄 Переход к Шагу 3 (ожидание кода)\n")
