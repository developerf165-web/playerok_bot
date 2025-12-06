"""
Модуль для проверки блокировок CloudFlare и Playerok
Важно для обнаружения проблем с прокси
"""
from playwright.async_api import Page
from bot.utils.debug_logger import DebugLogger


class BlockChecker:
    """Класс для проверки блокировок"""
    
    def __init__(self, page: Page, debug: DebugLogger):
        self.page = page
        self.debug = debug
    
    async def check_for_403_block(self) -> bool:
        """
        Проверка: заблокировал ли нас Playerok (403 ошибка)
        Эта функция проверяет наличие CloudFlare challenge
        
        Returns:
            True если заблокированы, False если всё ок
        """
        try:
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



