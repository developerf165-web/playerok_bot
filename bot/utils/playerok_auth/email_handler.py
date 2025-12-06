"""
Модуль для обработки ввода email
"""
import asyncio
from typing import Optional, Tuple
from playwright.async_api import Page
from bot.utils.debug_logger import DebugLogger
from bot.utils.playerok_auth.error_checker import ErrorChecker


class EmailHandler:
    """Класс для обработки ввода email"""
    
    SELECTORS = {
        'email_input': "input[name='email']",
        'submit_button': "button[type='submit']",
        'code_container': ".react-code-input"
    }
    
    def __init__(self, page: Page, debug: DebugLogger):
        self.page = page
        self.debug = debug
        self.error_checker = ErrorChecker(page, debug)
    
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
            
            # 11. Проверка ошибок
            has_error, error_text = await self.error_checker.check_for_errors()
            
            if has_error:
                self.debug.log_step(f"❌ ОШИБКА ОТ СЕРВЕРА: {error_text}", level="error")
                return False, error_text
            
            # 12. Проверка: Появились ли поля для кода?
            code_appeared = await self._wait_for_code_inputs(timeout=15000)
            
            if code_appeared:
                self.debug.log_step("✅ Поля для кода появились!")
                return True, None
            else:
                # Если код не появился, проверяем ошибки еще раз
                has_error, error_text = await self.error_checker.check_for_errors()
                if has_error:
                    return False, error_text
                else:
                    return False, "Поля для кода не появились, но ошибки нет"
            
        except Exception as e:
            self.debug.log_error(e, "enter_email")
            await self.debug.save_page_state(self.page, "email_entry_error")
            return False, f"Ошибка: {str(e)}"
    
    async def _wait_for_code_inputs(self, timeout: int = 10000) -> bool:
        """Ожидание появления полей для кода"""
        try:
            self.debug.log_step("⏳ Ожидание полей для кода...")
            
            # Ожидание container кода
            await self.page.wait_for_selector(
                self.SELECTORS['code_container'],
                state='attached',
                timeout=timeout
            )
            
            # Проверка input полей кода
            code_inputs = await self.page.query_selector_all(".react-code-input input[type='number']")
            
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
        """Ожидание ответа GraphQL от сервера"""
        try:
            self.debug.log_step("⏳ Ожидание GraphQL ответа...")
            
            # Ждем появления либо полей кода, либо сообщения об ошибке
            await asyncio.sleep(2)
            
            # Проверка на 403 ошибку в консоли
            has_error, error_msg = await self.error_checker.check_for_errors()
            
            if has_error:
                self.debug.log_step(f"❌ GraphQL вернул ошибку: {error_msg}", level="error")
                return False
            
            return True
            
        except Exception as e:
            self.debug.log_step(f"Ошибка при ожидании GraphQL: {e}", level="debug")
            return False



