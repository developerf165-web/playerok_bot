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

# Форматтер для логов
formatter = logging.Formatter(
    '%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Handler для файла
file_handler = logging.FileHandler(LOGS_DIR / "debug.log", encoding='utf-8')
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)

# Handler для консоли (терминала)
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

# Добавление handlers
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
    
    async def save_page_state(self, page: Page, description: str = "state"):
        """
        Полное сохранение состояния страницы:
        - HTML
        - Screenshot
        - URL
        - Консоль браузера
        """
        try:
            # Имя файла с timestamp
            filename_base = f"user{self.user_id}_{self.timestamp}_{self.step_counter}_{description}"
            
            # 1. Сохранение HTML
            html_content = await page.content()
            html_file = HTML_DIR / f"{filename_base}.html"
            html_file.write_text(html_content, encoding='utf-8')
            self.log_step(f"💾 HTML сохранен: {html_file.name}")
            
            # 2. Снятие screenshot
            screenshot_file = SCREENSHOTS_DIR / f"{filename_base}.png"
            await page.screenshot(path=str(screenshot_file), full_page=True)
            self.log_step(f"📸 Screenshot сохранен: {screenshot_file.name}")
            
            # 3. Запись URL
            current_url = page.url
            self.log_step(f"🔗 Текущий URL: {current_url}", level="debug")
            
            # 4. Проверка важных элементов
            await self._check_important_elements(page)
            
            return html_file, screenshot_file
            
        except Exception as e:
            self.log_step(f"❌ Ошибка при сохранении state: {e}", level="error")
            return None, None
    
    async def _check_important_elements(self, page: Page):
        """Проверка наличия важных элементов на странице"""
        elements_to_check = {
            "input[name='email']": "Email input",
            "button[type='submit']": "Submit button",
            ".react-code-input": "Code input",
            "p.MuiTypography-root": "Error message",
            ".MuiAlert-message": "Alert message"
        }
        
        for selector, name in elements_to_check.items():
            try:
                element = await page.query_selector(selector)
                if element:
                    is_visible = await element.is_visible()
                    status = "✅ ВИДИМЫЙ" if is_visible else "⚠️ СКРЫТЫЙ"
                    self.log_step(f"{status} | {name}: {selector}", level="debug")
                else:
                    self.log_step(f"❌ НЕ НАЙДЕН | {name}: {selector}", level="debug")
            except Exception as e:
                self.log_step(f"⚠️ Ошибка при проверке {name}: {e}", level="debug")
    
    async def log_console_messages(self, page: Page):
        """Прослушивание сообщений консоли браузера"""
        def handle_console(msg):
            console_type = msg.type
            console_text = msg.text
            
            if console_type == "error":
                self.log_step(f"🔴 КОНСОЛЬ БРАУЗЕРА (ERROR): {console_text}", level="error")
            elif console_type == "warning":
                self.log_step(f"🟡 КОНСОЛЬ БРАУЗЕРА (WARNING): {console_text}", level="warning")
            else:
                self.log_step(f"⚪ КОНСОЛЬ БРАУЗЕРА: {console_text}", level="debug")
        
        page.on("console", handle_console)
        self.log_step("👂 Прослушивание консоли браузера активировано")
    
    async def log_network_requests(self, page: Page):
        """Запись всех сетевых запросов"""
        def handle_request(request):
            self.log_step(f"📤 REQUEST: {request.method} {request.url}", level="debug")
        
        def handle_response(response):
            status = response.status
            status_emoji = "✅" if 200 <= status < 300 else "❌"
            self.log_step(f"📥 RESPONSE: {status_emoji} {status} | {response.url}", level="debug")
        
        page.on("request", handle_request)
        page.on("response", handle_response)
        self.log_step("🌐 Запись сетевых запросов активирована")
    
    def log_error(self, error: Exception, context: str = ""):
        """Полная запись ошибки"""
        import traceback
        error_details = "".join(traceback.format_exception(type(error), error, error.__traceback__))
        
        self.log_step(f"💥 ОШИБКА в {context}:", level="error")
        self.log_step(f"Тип: {type(error).__name__}", level="error")
        self.log_step(f"Сообщение: {str(error)}", level="error")
        self.log_step(f"Traceback:\n{error_details}", level="error")
    
    def close(self):
        """Завершение сессии"""
        logger.info(f"🏁 Завершение сессии: USER_ID={self.user_id}, Всего шагов: {self.step_counter}\n")


# Короткие функции для удобного использования
def log_info(message: str):
    logger.info(message)

def log_error(message: str):
    logger.error(message)

def log_warning(message: str):
    logger.warning(message)

def log_debug(message: str):
    logger.debug(message)