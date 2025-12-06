"""
Модуль для проверки ошибок на странице авторизации
"""
from typing import Optional, Tuple
from playwright.async_api import Page
from bot.utils.debug_logger import DebugLogger


class ErrorChecker:
    """Класс для проверки ошибок на странице"""
    
    SELECTORS = {
        'error_message': "p.MuiTypography-root.MuiTypography-14.mui-vhrcvx",
        'alert_message': ".MuiAlert-message",
        'email_input': "input[name='email']"
    }
    
    def __init__(self, page: Page, debug: DebugLogger):
        self.page = page
        self.debug = debug
    
    async def check_for_errors(self) -> Tuple[bool, Optional[str]]:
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



