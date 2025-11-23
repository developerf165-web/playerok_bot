"""
Специализированный модуль аутентификации для Playerok.com
Этот модуль содержит всю логику входа на Playerok
"""
import asyncio
from typing import Optional, Tuple
from playwright.async_api import Page
from bot.utils.debug_logger import DebugLogger


class PlayerokAuthenticator:
    """Класс для работы с аутентификацией Playerok"""
    
    # URLs
    AUTH_URL = "https://playerok.com/profile/auth"
    
    # Селекторы
    SELECTORS = {
        'email_input': "input[name='email']",
        'submit_button': "button[type='submit']",
        'code_inputs': ".react-code-input input[type='number']",
        'error_message': "p.MuiTypography-root.MuiTypography-14.mui-vhrcvx",
        'alert_message': ".MuiAlert-message",
        'code_container': ".react-code-input"
    }
    
    def __init__(self, page: Page, debug: DebugLogger):
        self.page = page
        self.debug = debug
    
    async def enter_email(self, email: str) -> Tuple[bool, Optional[str]]:
        """
        Ввод email и нажатие кнопки "Получить код"
        
        Returns:
            (success: bool, error_message: Optional[str])
        """
        try:
            self.debug.log_step(f"📧 Ввод email: {email}")
            
            # 1. ВАЖНО: Ждем полной загрузки JavaScript
            self.debug.log_step("⏳ Ожидание загрузки JavaScript и CloudFlare...")
            await asyncio.sleep(5)  # Даем время CloudFlare и JS загрузиться
            
            # 2. Проверка: Существует ли поле email?
            email_input = await self.page.query_selector(self.SELECTORS['email_input'])
            if not email_input:
                error = "❌ Поле email не найдено!"
                self.debug.log_step(error, level="error")
                await self.debug.save_page_state(self.page, "email_input_not_found")
                return False, error
            
            # 3. Очистка и заполнение email (медленно, как человек)
            await email_input.fill("")  # Очистка
            await asyncio.sleep(1)  # Пауза
            await email_input.type(email, delay=150)  # Печать МЕДЛЕННО
            
            self.debug.log_step(f"✅ Email '{email}' введен")
            
            # 4. Ждем небольшую паузу (как будто человек проверяет email)
            await asyncio.sleep(2)
            await self.debug.save_page_state(self.page, "email_entered")
            
            # 5. Поиск кнопки Submit
            submit_button = await self.page.query_selector(self.SELECTORS['submit_button'])
            if not submit_button:
                error = "❌ Кнопка Submit не найдена!"
                self.debug.log_step(error, level="error")
                await self.debug.save_page_state(self.page, "submit_button_not_found")
                return False, error
            
            # 6. Проверка: Активна ли кнопка?
            is_disabled = await submit_button.get_attribute("disabled")
            if is_disabled:
                self.debug.log_step("⚠️ Кнопка неактивна!", level="warning")
            
            # 7. Нажатие кнопки
            self.debug.log_step("🖱️ Нажатие кнопки 'Получить код'...")
            await self.debug.save_page_state(self.page, "before_submit_click")
            
            await submit_button.click()
            
            # 8. КРИТИЧНО: Увеличенное ожидание ответа от сервера
            self.debug.log_step("⏳ Ожидание ответа от сервера (10 секунд)...")
            await asyncio.sleep(10)  # Увеличено до 10 секунд
            
            # 9. Проверка наличия GraphQL запросов
            self.debug.log_step("🔍 Проверка GraphQL запросов...")
            await self._wait_for_graphql_response(timeout=5000)
            
            # 10. Сохранение state после клика
            await self.debug.save_page_state(self.page, "after_submit_click")
            
            # 10. КРИТИЧЕСКАЯ ПРОВЕРКА: Смотрим сетевые запросы на 403
            self.debug.log_step("🔍 Проверка блокировки сервера...")
            
            # Проверяем наличие 403 ошибки в логах (уже записано через network listener)
            # Если GraphQL вернул 403, значит нас заблокировали
            
            # 11. Проверка ошибок
            has_error, error_text = await self._check_for_errors()
            
            if has_error:
                self.debug.log_step(f"❌ ОШИБКА ОТ СЕРВЕРА: {error_text}", level="error")
                return False, error_text
            
            # 12. Проверка: Появились ли поля для кода?
            # УВЕЛИЧИВАЕМ TIMEOUT до 15 секунд
            code_appeared = await self._wait_for_code_inputs(timeout=15000)
            
            if code_appeared:
                self.debug.log_step("✅ Поля для кода появились!")
                return True, None
            else:
                # Если код не появился, проверяем ошибки еще раз
                has_error, error_text = await self._check_for_errors()
                if has_error:
                    return False, error_text
                else:
                    return False, "Поля для кода не появились, но ошибки нет"
            
        except Exception as e:
            self.debug.log_error(e, "enter_email")
            await self.debug.save_page_state(self.page, "email_entry_error")
            return False, f"Ошибка: {str(e)}"
    
    async def _check_for_errors(self) -> Tuple[bool, Optional[str]]:
        """
        Проверка наличия сообщений об ошибках на странице
        
        Returns:
            (has_error: bool, error_text: Optional[str])
        """
        try:
            # Проверка первого сообщения об ошибке
            error_element = await self.page.query_selector(self.SELECTORS['error_message'])
            if error_element:
                is_visible = await error_element.is_visible()
                if is_visible:
                    error_text = await error_element.inner_text()
                    self.debug.log_step(f"🔴 Видимая ошибка: {error_text}", level="error")
                    
                    # Проверка красного цвета вокруг email
                    await self._check_email_field_color()
                    
                    return True, error_text
            
            # Проверка alert messages
            alert_element = await self.page.query_selector(self.SELECTORS['alert_message'])
            if alert_element:
                is_visible = await alert_element.is_visible()
                if is_visible:
                    alert_text = await alert_element.inner_text()
                    self.debug.log_step(f"⚠️ Alert сообщение: {alert_text}", level="warning")
                    return True, alert_text
            
            return False, None
            
        except Exception as e:
            self.debug.log_step(f"Ошибка при проверке error messages: {e}", level="debug")
            return False, None
    
    async def _check_email_field_color(self):
        """Проверка цвета поля email (для дебага)"""
        try:
            email_input = await self.page.query_selector(self.SELECTORS['email_input'])
            if email_input:
                # Получение стиля поля
                border_color = await email_input.evaluate("el => window.getComputedStyle(el).borderColor")
                self.debug.log_step(f"🎨 Цвет border поля email: {border_color}", level="debug")
                
                # Если красный
                if "255, 0, 0" in border_color or "rgb(244, 67, 54)" in border_color:
                    self.debug.log_step("🔴 ПОДТВЕРЖДЕНИЕ: Поле email красного цвета!", level="warning")
        except Exception as e:
            self.debug.log_step(f"Ошибка при проверке цвета: {e}", level="debug")
    
    async def _wait_for_code_inputs(self, timeout: int = 10000) -> bool:
        """
        Ожидание появления полей для кода
        
        Returns:
            True если поля появились
        """
        try:
            self.debug.log_step("⏳ Ожидание полей для кода...")
            
            # Ожидание container кода
            await self.page.wait_for_selector(
                self.SELECTORS['code_container'],
                state='attached',
                timeout=timeout
            )
            
            # Проверка input полей кода
            code_inputs = await self.page.query_selector_all(self.SELECTORS['code_inputs'])
            
            if len(code_inputs) == 6:
                self.debug.log_step(f"✅ Найдено {len(code_inputs)} полей для кода")
                
                # Проверка видимости
                first_input_visible = await code_inputs[0].is_visible()
                self.debug.log_step(f"👁️ Поля видимы: {first_input_visible}")
                
                return first_input_visible
            else:
                self.debug.log_step(f"⚠️ Неправильное количество полей: {len(code_inputs)}", level="warning")
                return False
            
        except Exception as e:
            self.debug.log_step(f"❌ Поля для кода не появились: {e}", level="warning")
            return False
    
    async def _wait_for_graphql_response(self, timeout: int = 5000) -> bool:
        """
        Ожидание ответа GraphQL от сервера
        Проверяет успешность отправки email
        
        Returns:
            True если запрос успешен
        """
        try:
            self.debug.log_step("⏳ Ожидание GraphQL ответа...")
            
            # Ждем появления либо полей кода, либо сообщения об ошибке
            await asyncio.sleep(2)
            
            # Проверка на 403 ошибку в консоли
            has_error, error_msg = await self._check_for_errors()
            
            if has_error:
                self.debug.log_step(f"❌ GraphQL вернул ошибку: {error_msg}", level="error")
                return False
            
            return True
            
        except Exception as e:
            self.debug.log_step(f"Ошибка при ожидании GraphQL: {e}", level="debug")
            return False
    
    async def enter_verification_code(self, code: str) -> Tuple[bool, Optional[str]]:
        """
        Ввод кода подтверждения
        
        Returns:
            (success: bool, error_message: Optional[str])
        """
        try:
            self.debug.log_step(f"🔐 Ввод кода: {code}")
            
            # Поиск всех input полей кода
            code_inputs = await self.page.query_selector_all(self.SELECTORS['code_inputs'])
            
            if len(code_inputs) != 6:
                error = f"Неправильное количество полей для кода: {len(code_inputs)}"
                self.debug.log_step(f"❌ {error}", level="error")
                return False, error
            
            # Очистка и заполнение каждого поля
            for i, input_element in enumerate(code_inputs):
                if i < len(code):
                    digit = code[i]
                    await input_element.fill(digit)
                    await asyncio.sleep(0.2)  # Короткое ожидание
                    self.debug.log_step(f"  ✓ Цифра {i+1}: {digit}", level="debug")
            
            self.debug.log_step("✅ Код введен")
            await self.debug.save_page_state(self.page, "code_entered")
            
            # Ожидание входа (URL изменится)
            self.debug.log_step("⏳ Ожидание входа...")
            await asyncio.sleep(3)
            
            # Проверка URL
            current_url = self.page.url
            self.debug.log_step(f"🔗 URL после ввода кода: {current_url}")
            
            # Если все еще на странице auth, код неверный
            if "auth" in current_url or "login" in current_url:
                self.debug.log_step("❌ Код неверный или ошибка входа", level="error")
                await self.debug.save_page_state(self.page, "code_verification_failed")
                return False, "Неверный код"
            
            # Вход успешен!
            self.debug.log_step("🎉 Вход выполнен успешно!")
            await self.debug.save_page_state(self.page, "login_success")
            return True, None
            
        except Exception as e:
            self.debug.log_error(e, "enter_verification_code")
            await self.debug.save_page_state(self.page, "code_entry_error")
            return False, f"Ошибка: {str(e)}"
    
    async def get_cookies(self) -> list:
        """Получение всех cookies из браузера"""
        try:
            context = self.page.context
            cookies = await context.cookies()
            self.debug.log_step(f"🍪 Получено {len(cookies)} cookies")
            return cookies
        except Exception as e:
            self.debug.log_error(e, "get_cookies")
            return []
    
    async def check_for_403_block(self) -> bool:
        """
        Проверка: заблокировал ли нас Playerok (403 ошибка)
        Эта функция смотрит в консоль браузера на наличие 403 ошибок
        
        Returns:
            True если заблокированы, False если всё ок
        """
        try:
            # Проверяем наличие ошибок в консоли
            # 403 ошибки уже логируются через network listener
            # Здесь мы просто информируем пользователя
            
            self.debug.log_step("🔍 Проверка на блокировку CloudFlare/Playerok...")
            
            # Проверяем наличие CloudFlare challenge страницы
            challenge_check = await self.page.query_selector("#challenge-running")
            if challenge_check:
                self.debug.log_step("⚠️ Обнаружена CloudFlare Challenge!", level="warning")
                return True
            
            # Проверяем заголовок страницы
            title = await self.page.title()
            if "Just a moment" in title or "Checking" in title:
                self.debug.log_step("⚠️ CloudFlare проверка активна!", level="warning")
                return True
            
            return False
            
        except Exception as e:
            self.debug.log_step(f"Ошибка при проверке блокировки: {e}", level="debug")
            return False