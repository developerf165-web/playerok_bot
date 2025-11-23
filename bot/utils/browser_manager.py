"""
Модуль управления браузером через CDP (Chrome DevTools Protocol).
Самый надежный метод обхода Cloudflare.
"""
import asyncio
import random
import subprocess
import os
import shutil
from pathlib import Path
from typing import Optional, Dict
from playwright.async_api import async_playwright, BrowserContext, Page, Playwright, Browser
from bot.utils.debug_logger import DebugLogger, log_info, log_error, log_warning

# Хранилище активных сессий
active_browsers: Dict[int, Dict] = {}

# Папка для профилей
PROFILES_DIR = Path("bot/browser_profiles")
PROFILES_DIR.mkdir(parents=True, exist_ok=True)

class BrowserManager:
    """Класс для управления браузером через подключение к порту отладки"""
    
    def __init__(self, user_id: int, debug_logger: DebugLogger, proxy: str = None):
        self.user_id = user_id
        self.debug = debug_logger
        self.proxy = proxy  # 👈 НОВОЕ: Прокси формата "ip:port:user:pass" или None
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.user_data_dir = PROFILES_DIR / str(user_id)
        self.chrome_process = None

    def _find_chrome_executable(self):
        """Поиск пути к Chrome на Windows"""
        paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Users\%USERNAME%\AppData\Local\Google\Chrome\Application\chrome.exe",
        ]
        for path in paths:
            expanded_path = os.path.expandvars(path)
            if os.path.exists(expanded_path):
                return expanded_path
        return None

    async def launch_browser(self, headless: bool = False) -> Page:
        """
        Запуск Chrome через subprocess и подключение через CDP.
        Это обходит 99% детектов, так как браузер запущен не Playwright'ом.
        """
        try:
            self.debug.log_step("🔧 Инициализация Playwright...")
            self.playwright = await async_playwright().start()
            
            # 1. Находим Chrome
            chrome_path = self._find_chrome_executable()
            if not chrome_path:
                raise Exception("❌ Google Chrome не найден! Установите его в стандартную папку.")

            self.debug.log_step(f"🚀 Запуск системного Chrome процесс...")

            # 2. Формируем аргументы запуска
            # Используем уникальный порт для каждого юзера, чтобы не конфликтовать
            # Но для простоты пока используем 9222 (значит только 1 поток за раз)
            debug_port = 9222 
            
            args = [
                chrome_path,
                f"--remote-debugging-port={debug_port}",
                f"--user-data-dir={self.user_data_dir.absolute()}",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-blink-features=AutomationControlled", # Важно!
            ]
            
            # 🔥 НОВОЕ: Добавление прокси если указан
            if self.proxy:
                parts = self.proxy.split(":")
                if len(parts) >= 2:
                    proxy_server = f"{parts[0]}:{parts[1]}"
                    args.append(f"--proxy-server={proxy_server}")
                    self.debug.log_step(f"🌐 Прокси установлен: {proxy_server}")
            
            args.append("https://playerok.com/profile/auth")  # Открываем сайт
            
            if headless:
                args.append("--headless=new")

            # 3. Запускаем Chrome как отдельный процесс
            self.chrome_process = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            # Даем браузеру время на запуск
            self.debug.log_step("⏳ Ждем запуска Chrome (4 сек)...")
            await asyncio.sleep(4)

            # 4. Подключаемся к браузеру через WebSocket
            self.debug.log_step(f"🔌 Подключение к localhost:{debug_port}...")
            
            try:
                self.browser = await self.playwright.chromium.connect_over_cdp(f"http://localhost:{debug_port}")
            except Exception as e:
                self.debug.log_error(e, "connect_over_cdp")
                raise Exception("Не удалось подключиться к браузеру. Убедитесь, что все окна Chrome закрыты перед запуском.")

            # Получаем контекст и страницу
            self.context = self.browser.contexts[0]
            self.page = self.context.pages[0] if self.context.pages else await self.context.new_page()

            # 5. Скрипты маскировки (на всякий случай, хотя CDP метод уже мощный)
            await self.page.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            """)
            
            # Активация логов
            await self.debug.log_console_messages(self.page)

            active_browsers[self.user_id] = {
                "playwright": self.playwright,
                "browser": self.browser,
                "process": self.chrome_process,
                "page": self.page,
                "debug": self.debug
            }
            
            self.debug.log_step("✅ Успешное подключение к Chrome!")
            return self.page
            
        except Exception as e:
            self.debug.log_error(e, "launch_browser")
            await self.cleanup()
            raise

    async def navigate_to(self, url: str, timeout: int = 60000) -> bool:
        """Переход по URL (или проверка, если уже открыт)"""
        try:
            current_url = self.page.url
            if url in current_url:
                self.debug.log_step("✅ Уже на нужной странице")
                return True

            self.debug.log_step(f"🔗 Переход на: {url}")
            await self.page.goto(url, timeout=timeout, wait_until='domcontentloaded')
            
            # Проверка CloudFlare
            title = await self.page.title()
            if "Just a moment" in title or await self.page.query_selector("#challenge-running"):
                self.debug.log_step("⚠️ CloudFlare! Ждем 10 сек...", level="warning")
                await asyncio.sleep(10)
            
            return True
        except Exception as e:
            self.debug.log_error(e, "navigate_to")
            return False

    async def wait_and_check(self, selector: str, timeout: int = 5000) -> bool:
        try:
            element = await self.page.wait_for_selector(selector, timeout=timeout, state='visible')
            return bool(element)
        except:
            return False

    async def cleanup(self):
        """Очистка ресурсов и убийство процесса Chrome"""
        try:
            self.debug.log_step("🧹 Закрытие соединения...")
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            
            # Убиваем процесс Chrome, если он был запущен нами
            if self.chrome_process:
                self.debug.log_step("💀 Завершение процесса Chrome...")
                self.chrome_process.kill()
            
            if self.user_id in active_browsers:
                del active_browsers[self.user_id]
        except Exception:
            pass

async def close_session(user_id: int):
    if user_id in active_browsers:
        session = active_browsers[user_id]
        browser_mgr = BrowserManager(user_id, session['debug'])
        browser_mgr.chrome_process = session.get('process')
        browser_mgr.browser = session.get('browser')
        browser_mgr.playwright = session.get('playwright')
        await browser_mgr.cleanup()