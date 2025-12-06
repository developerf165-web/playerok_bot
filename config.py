"""
Конфигурация проекта
Здесь настраиваются все основные параметры работы бота
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ═══════════════════════════════════════════════════════════
#                    ОСНОВНЫЕ НАСТРОЙКИ
# ═══════════════════════════════════════════════════════════

BOT_TOKEN = os.getenv("BOT_TOKEN")
DB_URL = os.getenv("DB_LITE", "sqlite+aiosqlite:///bot/database/database.db")

# ═══════════════════════════════════════════════════════════
#                    РЕЖИМ КОР (MODE)
# ═══════════════════════════════════════════════════════════

# 🔥 APP_MODE определяет, как работает бот:
# 'LOCAL'  - Видимый браузер, прокси не обязателен, лог в консоль
# 'SERVER' - Headless браузер, прокси обязателен, лог в файл
APP_MODE = os.getenv("APP_MODE", "LOCAL").upper()

# 🛡️ НАСТРОЙКИ ПРОКСИ
# Если True, бот не запустится без рабочего прокси (важно для сервера)
CHECK_PROXY_BEFORE_START = (APP_MODE == "SERVER")
REQUIRE_PROXY = CHECK_PROXY_BEFORE_START # Alias for backward compatibility

# 🖥️ НАСТРОЙКИ БРАУЗЕРА
IS_SERVER = (APP_MODE == "SERVER")
BROWSER_HEADLESS = IS_SERVER

# Путь к Chrome (авто-поиск если не задан)
CHROME_PATH = os.getenv("CHROME_PATH", None)

# Аргументы запуска Chrome (Stealth)
BROWSER_ARGS = [
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-blink-features=AutomationControlled",
    "--disable-infobars",
    "--excludeSwitches=enable-automation",
    "--use-gl=swiftshader",  # Экономия ресурсов GPU
    "--disable-gpu",
]

# ═══════════════════════════════════════════════════════════
#                    НАСТРОЙКИ PLAYEROK
# ═══════════════════════════════════════════════════════════

PLAYEROK_BASE_URL = "https://playerok.com"
PLAYEROK_AUTH_URL = f"{PLAYEROK_BASE_URL}/profile/auth"
PLAYEROK_CHAT_URL = f"{PLAYEROK_BASE_URL}/chat"
