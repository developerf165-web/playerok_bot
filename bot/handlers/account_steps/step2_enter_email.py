"""
Шаг 2: Ввод email и отправка кода верификации
"""
import asyncio
import random
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from bot.states import AddAccountSG
from bot.utils.debug_logger import DebugLogger
from bot.utils.browser_manager import BrowserManager, active_browsers, close_session
from bot.services.proxy_selector import format_proxy_for_browser


async def process_email_and_send_code(message: Message, state: FSMContext):
    """
    Обработка введенного email и отправка кода верификации
    
    Этапы:
    1. Получение proxy из state (если есть)
    2. Запуск браузера (с прокси или без)
    3. Переход на страницу авторизации
    4. Ввод email с имитацией действий человека
    5. Клик по кнопке отправки
    6. Ожидание поля ввода кода
    """
    email = message.text.strip()
    user_id = message.from_user.id
    
    # Закрываем старую сессию если есть
    if user_id in active_browsers:
        await close_session(user_id)
    
    # Получаем данные прокси из state (если есть)
    data = await state.get_data()
    proxy_string = data.get("proxy_string")  # ip:port:user:pass или None
    
    debug = DebugLogger(user_id=user_id, session_name="add_account")
    
    if proxy_string:
        progress_msg = await message.answer("⏳ Запускаю Chrome через прокси...")
    else:
        progress_msg = await message.answer("⏳ Запускаю Chrome...")
    
    # Создаем менеджер браузера
    browser_mgr = BrowserManager(
        user_id=user_id, 
        debug_logger=debug,
        proxy=proxy_string  # Передаем прокси (или None)
    )
    
    try:
        # Запуск браузера
        page = await browser_mgr.launch_browser(headless=False)
        await progress_msg.edit_text("⏳ Браузер открыт. Ждем загрузки...")
        
        # Переход на страницу авторизации
        await browser_mgr.navigate_to("https://playerok.com/profile/auth")
        await asyncio.sleep(5)
        
        email_selector = "input[name='email']"
        submit_btn_selector = "button[type='submit']"
        
        if await browser_mgr.wait_and_check(email_selector):
            debug.log_step("✍️ Имитация действий человека...")
            
            # 1. Очистка и ввод email
            await page.click(email_selector)
            await page.press(email_selector, "Control+A")
            await page.press(email_selector, "Backspace")
            
            # Печатаем посимвольно с задержкой
            for char in email:
                await page.keyboard.type(char)
                await asyncio.sleep(random.uniform(0.05, 0.15))
            
            debug.log_step("📧 Email введен")
            
            # 2. Клик в пустое место (имитация Blur)
            try: 
                await page.click("h2", timeout=1000) 
            except: 
                pass
            await asyncio.sleep(1)
            
            # 3. Клик по кнопке мышкой
            submit_btn = page.locator(submit_btn_selector)
            btn_box = await submit_btn.bounding_box()
            
            if btn_box:
                # Двигаем мышку к кнопке
                await page.mouse.move(
                    btn_box["x"] + btn_box["width"] / 2,
                    btn_box["y"] + btn_box["height"] / 2,
                    steps=15
                )
                await asyncio.sleep(0.3)
                await page.mouse.down()
                await asyncio.sleep(0.1)
                await page.mouse.up()
            else:
                await submit_btn.click()

            debug.log_step("🖱️ Клик отправлен. Ждем появления поля кода...")
            await progress_msg.edit_text("⏳ Данные отправлены. Ждем форму кода...")
            
            # 4. Ожидание поля кода
            await asyncio.sleep(3)
            
            # Проверяем, исчезла ли кнопка
            if not await submit_btn.is_visible():
                debug.log_step("✅ Кнопка исчезла, переход на следующий этап")
            
            await progress_msg.edit_text(
                f"✅ <b>Код отправлен!</b>\n\n"
                f"Не обращайте внимания, если браузер выглядит зависшим.\n"
                f"📧 Проверьте почту <b>{email}</b>\n"
                f"🔐 Отправьте мне <b>код</b> сюда:",
                parse_mode="HTML"
            )
            
            await state.update_data(email=email)
            await state.set_state(AddAccountSG.waiting_for_code)
            
        else:
            raise Exception("Не найдено поле Email")

    except Exception as e:
        debug.log_error(e, "process_email")
        await progress_msg.edit_text(
            f"⚠️ Возникла ошибка, но попробуйте ввести код, если он пришел.\n"
            f"Ошибка: {str(e)}"
        )
        # Если критическая ошибка - очищаем
        if "Target closed" in str(e):
            await browser_mgr.cleanup()
            await state.clear()
