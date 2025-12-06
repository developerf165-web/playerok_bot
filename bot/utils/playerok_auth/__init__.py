"""
Специализированный модуль аутентификации для Playerok.com
Разделен на подмодули для удобства поддержки

Структура:
- email_handler.py - обработка ввода email
- code_handler.py - обработка ввода кода верификации
- error_checker.py - проверка ошибок на странице
- block_checker.py - проверка блокировок CloudFlare
"""
from typing import Optional, Tuple
from playwright.async_api import Page
from bot.utils.debug_logger import DebugLogger
from bot.utils.playerok_auth.email_handler import EmailHandler
from bot.utils.playerok_auth.code_handler import CodeHandler
from bot.utils.playerok_auth.block_checker import BlockChecker


class PlayerokAuthenticator:
    """Класс для работы с аутентификацией Playerok"""
    
    # URLs
    AUTH_URL = "https://playerok.com/profile/auth"
    
    def __init__(self, page: Page, debug: DebugLogger):
        self.page = page
        self.debug = debug
        
        # Инициализируем обработчики
        self.email_handler = EmailHandler(page, debug)
        self.code_handler = CodeHandler(page, debug)
        self.block_checker = BlockChecker(page, debug)
    
    async def enter_email(self, email: str) -> Tuple[bool, Optional[str]]:
        """
        Ввод email и нажатие кнопки "Получить код"
        
        Returns:
            (success: bool, error_message: Optional[str])
        """
        return await self.email_handler.enter_email(email)
    
    async def enter_verification_code(self, code: str) -> Tuple[bool, Optional[str]]:
        """
        Ввод кода подтверждения
        
        Returns:
            (success: bool, error_message: Optional[str])
        """
        return await self.code_handler.enter_verification_code(code)
    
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
        
        Returns:
            True если заблокированы, False если всё ок
        """
        return await self.block_checker.check_for_403_block()

__all__ = ['PlayerokAuthenticator']



