"""
Модуль для получения данных профиля с Playerok
"""
import asyncio
from playwright.async_api import Page
from bot.utils.debug_logger import DebugLogger


class PlayerokProfile:
    """Класс для работы с профилем Playerok"""
    
    def __init__(self, page: Page, debug: DebugLogger):
        self.page = page
        self.debug = debug
    
    async def get_username(self) -> tuple[bool, str]:
        """
        Получение имени пользователя из профиля
        
        Returns:
            (успех, логин или ошибка)
        """
        try:
            self.debug.log_step("🔍 Поиск логина в профиле...")
            
            # Ожидание загрузки профиля
            await asyncio.sleep(3)
            
            # Возможные селекторы для имени пользователя
            selectors = [
                "div.profile-username",
                "span.username",
                "h1.profile-name",
                "[data-testid='username']",
                ".user-info .name",
                "div.user-nickname",
                "span.user-login"
            ]
            
            for selector in selectors:
                try:
                    element = await self.page.wait_for_selector(selector, timeout=2000)
                    if element:
                        username = await element.inner_text()
                        username = username.strip()
                        
                        if username:
                            self.debug.log_success(f"✅ Логин найден: {username}")
                            return True, username
                except:
                    continue
            
            # Если ни один селектор не сработал - проверяем URL
            current_url = self.page.url
            if "/profile/" in current_url:
                # Попытка извлечь логин из URL
                parts = current_url.split("/profile/")
                if len(parts) > 1:
                    username = parts[1].split("/")[0].split("?")[0]
                    self.debug.log_warning(f"⚠️ Логин извлечен из URL: {username}")
                    return True, username
            
            self.debug.log_error("❌ Логин не найден")
            return False, "unknown_user"
            
        except Exception as e:
            self.debug.log_error(f"Ошибка при получении логина: {e}")
            return False, f"error_{str(e)[:20]}"
    
    async def get_profile_info(self) -> dict:
        """
        Получение полной информации о профиле
        
        Returns:
            Словарь с данными профиля
        """
        try:
            self.debug.log_step("📊 Получение данных профиля...")
            
            profile_data = {
                "username": None,
                "balance": None,
                "rating": None,
                "sales_count": None
            }
            
            # Получение логина
            success, username = await self.get_username()
            if success:
                profile_data["username"] = username
            
            # Попытка получить баланс
            try:
                balance_elem = await self.page.wait_for_selector(
                    "span.balance, div.user-balance", 
                    timeout=2000
                )
                if balance_elem:
                    profile_data["balance"] = await balance_elem.inner_text()
            except:
                pass
            
            # Попытка получить рейтинг
            try:
                rating_elem = await self.page.wait_for_selector(
                    "span.rating, div.user-rating", 
                    timeout=2000
                )
                if rating_elem:
                    profile_data["rating"] = await rating_elem.inner_text()
            except:
                pass
            
            self.debug.log_success(f"✅ Данные профиля: {profile_data}")
            return profile_data
            
        except Exception as e:
            self.debug.log_error(f"Ошибка при получении данных профиля: {e}")
            return {"username": None, "error": str(e)}