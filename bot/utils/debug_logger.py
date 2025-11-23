"""
Полная система логирования для дебага проблем с Playwright
Этот модуль записывает все операции и сохраняет HTML + screenshots
"""
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Optional
from playwright.async_api import Page
import traceback

# Создание папок для логов
LOGS_DIR = Path("bot/logs")
SCREENSHOTS_DIR = LOGS_DIR / "screenshots"
HTML_DIR = LOGS_DIR / "html_pages"

# Автоматическое создание папок
for directory in [LOGS_DIR, SCREENSHOTS_DIR, HTML_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Настройка logger
logger = logging.getLogger("PlayerokDebug")
logger.setLevel(logging.DEBUG)

# Форматтер
formatter = logging.Formatter(
    '%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# File handler
file_handler = logging.FileHandler(LOGS_DIR / "debug.log", encoding='utf-8')
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

logger.addHandler(file_handler)
logger.addHandler(console_handler)


class DebugLogger:
    """Класс для полной записи всех операций с Playwright"""
    
    def __init__(self, user_id: int, session_name: str = "session"):
        self.user_id = user_id
        self.session_name = session_name
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.step_counter = 0
        
        logger.info(f"🚀 Начало новой сессии: USER_ID={user_id}, SESSION={session_name}")
    
    def log_step(self, message: str, level: str = "info"):
        """Запись шага с номером"""
        self.step_counter += 1
        log_msg = f"[ШАГ {self.step_counter}] {message}"
        
        if level == "error":
            logger.error(log_msg)
        elif level == "warning":
            logger.warning(log_msg)
        elif level == "debug":
            logger.debug(log_msg)
        else:
            logger.info(log_msg)

    # ✔ ДОБАВЛЕННАЯ ФУНКЦИЯ (исправляет ошибку №1)
    def log_warning(self, message: str):
        self.log_step(message, level="warning")

    # ✔ ОБНОВЛЁННАЯ ФУНКЦИЯ log_error (исправляет ошибку №2)
    def log_error(self, error, context: str = ""):
        """Логирование исключений — безопасно даже если error = str"""

        if isinstance(error, Exception):
            # Настоящая ошибка Python — выводим traceback
            error_details = "".join(
                traceback.format_exception(type(error), error, error.__traceback__)
            )
        else:
            # Просто строка — без traceback
            error_details = str(error)

        if context:
            self.log_step(f"💥 ОШИБКА в {context}:", level="error")

        self.log_step(f"Сообщение: {error_details}", level="error")

    async def save_page_state(self, page: Page, description: str = "state"):
        try:
            filename_base = f"user{self.user_id}_{self.timestamp}_{self.step_counter}_{description}"
            
            # HTML
            html_content = await page.content()
            html_file = HTML_DIR / f"{filename_base}.html"
            html_file.write_text(html_content, encoding='utf-8')
            self.log_step(f"💾 HTML сохранен: {html_file.name}")
            
            # Screenshot
            screenshot_file = SCREENSHOTS_DIR / f"{filename_base}.png"
            await page.screenshot(path=str(screenshot_file), full_page=True)
            self.log_step(f"📸 Screenshot сохранен: {screenshot_file.name}")
            
            # URL
            self.log_step(f"🔗 Текущий URL: {page.url}", level="debug")
            
            await self._check_important_elements(page)
            
            return html_file, screenshot_file
            
        except Exception as e:
            self.log_error(e, context="save_page_state")
            return None, None

    async def _check_important_elements(self, page: Page):
        elements = {
            "input[name='email']": "Email input",
            "button[type='submit']": "Submit button",
            ".react-code-input": "Code input",
            "p.MuiTypography-root": "Error message",
            ".MuiAlert-message": "Alert message"
        }
        
        for selector, name in elements.items():
            try:
                element = await page.query_selector(selector)
                if element:
                    visible = await element.is_visible()
                    status = "✅ ВИДИМЫЙ" if visible else "⚠️ СКРЫТЫЙ"
                    self.log_step(f"{status} | {name}: {selector}", level="debug")
                else:
                    self.log_step(f"❌ НЕ НАЙДЕН | {name}: {selector}", level="debug")
            except Exception as e:
                self.log_step(f"⚠️ Ошибка проверки {name}: {e}", level="debug")
    
    async def log_console_messages(self, page: Page):
        def handler(msg):
            if msg.type == "error":
                self.log_step(f"🔴 КОНСОЛЬ (ERROR): {msg.text}", level="error")
            elif msg.type == "warning":
                self.log_step(f"🟡 КОНСОЛЬ (WARNING): {msg.text}", level="warning")
            else:
                self.log_step(f"⚪ КОНСОЛЬ: {msg.text}", level="debug")
        
        page.on("console", handler)
        self.log_step("👂 Прослушивание консоли браузера активировано")

    async def log_network_requests(self, page: Page):
        page.on("request", lambda r: self.log_step(f"📤 REQUEST: {r.method} {r.url}", level="debug"))
        page.on("response", lambda r: self.log_step(f"📥 RESPONSE {r.status}: {r.url}", level="debug"))
        self.log_step("🌐 Запись сетевых запросов активирована")

    def close(self):
        logger.info(f"🏁 Завершение сессии: USER_ID={self.user_id}, Всего шагов: {self.step_counter}\n")


# Короткие функции
def log_info(message: str):
    logger.info(message)

def log_error(message: str):
    logger.error(message)

def log_warning(message: str):
    logger.warning(message)

def log_debug(message: str):
    logger.debug(message)
