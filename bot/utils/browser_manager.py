"""
Модуль управления браузером с анти-бот настройками
Этот модуль открывает, хранит и закрывает браузеры с специальными stealth настройками
"""
import asyncio
import json
from pathlib import Path
from typing import Optional, Dict
from playwright.async_api import async_playwright, Browser, BrowserContext, Page, Playwright
from bot.utils.debug_logger import DebugLogger, log_info, log_error, log_warning

# Хранилище активных сессий
active_browsers: Dict[int, Dict] = {}

# Путь к сохраненным cookies
SAVED_COOKIES_FILE = Path("bot/saved_cookies.json")


class BrowserManager:
    """Класс для управления браузером с stealth возможностями"""
    
    def __init__(self, user_id: int, debug_logger: DebugLogger):
        self.user_id = user_id
        self.debug = debug_logger
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
    
    async def launch_browser(self, headless: bool = False) -> Page:
        """
        Открытие браузера с полными анти-бот настройками
        
        Args:
            headless: False = показывать браузер (для дебага)
                     True = скрытый режим (для продакшена)
        
        Returns:
            Page объект браузера
        """
        try:
            self.debug.log_step("🔧 Запуск Playwright...")
            self.playwright = await async_playwright().start()
            
            self.debug.log_step(f"🌐 Открытие браузера (headless={headless})...")
            
            # Настройки браузера для скрытия автоматизации
            self.browser = await self.playwright.chromium.launch(
                headless=headless,
                args=[
                    '--disable-blink-features=AutomationControlled',  # Скрывает Playwright
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-web-security',
                    '--disable-features=IsolateOrigins,site-per-process'
                ]
            )
            
            self.debug.log_step("⚙️ Создание контекста с stealth настройками...")
            
            # Контекст с точными настройками
            self.context = await self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                locale='ru-RU',
                timezone_id='Europe/Moscow',
                extra_http_headers={
                    'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1'
                }
            )
            
            # Скрытие webdriver
            await self.context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
                
                // Скрытие automation
                window.navigator.chrome = {
                    runtime: {}
                };
                
                // Добавление plugins
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5]
                });
                
                // Добавление languages
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['ru-RU', 'ru', 'en-US', 'en']
                });
            """)
            
            self.debug.log_step("📄 Открытие новой страницы...")
            self.page = await self.context.new_page()
            
            # Активация логирования
            await self.debug.log_console_messages(self.page)
            await self.debug.log_network_requests(self.page)
            
            # Сохранение в память
            active_browsers[self.user_id] = {
                "playwright": self.playwright,
                "browser": self.browser,
                "context": self.context,
                "page": self.page,
                "debug": self.debug
            }
            
            self.debug.log_step("✅ Браузер успешно открыт!")
            return self.page
            
        except Exception as e:
            self.debug.log_error(e, "launch_browser")
            await self.cleanup()
            raise
    
    async def navigate_to(self, url: str, timeout: int = 60000) -> bool:
        """
        Переход по URL с проверкой загрузки
        
        Returns:
            True если успешно, False если ошибка
        """
        try:
            self.debug.log_step(f"🔗 Переход на: {url}")
            
            # ВАЖНО: Ждем полной загрузки включая network idle
            response = await self.page.goto(url, timeout=timeout, wait_until='networkidle')
            
            if response:
                status = response.status
                self.debug.log_step(f"📥 Ответ: {status} {response.status_text}")
                
                # Дополнительное ожидание для CloudFlare
                self.debug.log_step("⏳ Ожидание CloudFlare проверки (5 сек)...")
                await asyncio.sleep(5)
                
                # Сохранение state после загрузки
                await self.debug.save_page_state(self.page, "page_loaded")
                
                return 200 <= status < 400
            
            return False
            
        except Exception as e:
            self.debug.log_error(e, "navigate_to")
            await self.debug.save_page_state(self.page, "navigation_error")
            return False
    
    async def wait_and_check(self, selector: str, timeout: int = 5000) -> bool:
        """
        Ожидание элемента и его проверка
        
        Returns:
            True если элемент найден и видим
        """
        try:
            self.debug.log_step(f"⏳ Ожидание элемента: {selector}")
            
            await self.page.wait_for_selector(selector, timeout=timeout, state='attached')
            element = await self.page.query_selector(selector)
            
            if element:
                is_visible = await element.is_visible()
                self.debug.log_step(f"{'✅' if is_visible else '⚠️'} Элемент {'видим' if is_visible else 'скрыт'}")
                return is_visible
            
            return False
            
        except Exception as e:
            self.debug.log_step(f"❌ Элемент не найден: {selector}", level="warning")
            return False
    
    async def cleanup(self):
        """Очистка всех ресурсов"""
        try:
            self.debug.log_step("🧹 Очистка ресурсов...")
            
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            
            if self.user_id in active_browsers:
                del active_browsers[self.user_id]
            
            self.debug.log_step("✅ Ресурсы очищены")
            
        except Exception as e:
            log_error(f"Ошибка при очистке: {e}")


async def close_session(user_id: int):
    """Закрытие сессии пользователя"""
    if user_id not in active_browsers:
        log_warning(f"Сессия для USER_ID={user_id} не найдена")
        return
    
    try:
        session = active_browsers[user_id]
        debug: DebugLogger = session.get('debug')
        
        if debug:
            debug.log_step("🔒 Закрытие сессии...")
        
        context = session.get('context')
        browser = session.get('browser')
        playwright = session.get('playwright')
        
        if context:
            await context.close()
        if browser:
            await browser.close()
        if playwright:
            await playwright.stop()
        
        del active_browsers[user_id]
        
        if debug:
            debug.close()
        
        log_info(f"✅ Сессия для USER_ID={user_id} закрыта")
        
    except Exception as e:
        log_error(f"Ошибка при закрытии сессии USER_ID={user_id}: {e}")