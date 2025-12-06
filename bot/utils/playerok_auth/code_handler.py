"""
Модуль для обработки ввода кода верификации
"""
import asyncio
from typing import Optional, Tuple
from playwright.async_api import Page
from bot.utils.debug_logger import DebugLogger


class CodeHandler:
    """Класс для обработки ввода кода верификации"""
    
    SELECTORS = {
        'code_inputs': ".react-code-input input[type='number']"
    }
    
    def __init__(self, page: Page, debug: DebugLogger):
        self.page = page
        self.debug = debug
    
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



