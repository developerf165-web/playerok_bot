"""
⚙️ Конфигуратсияи марказӣ
Танзимоти асосӣ барои бот
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# .env-ро бор мекунем
load_dotenv()

# ═══════════════════════════════════════════════════
# PATHS
# ═══════════════════════════════════════════════════
BASE_DIR = Path(__file__).resolve().parent.parent
LOGS_DIR = BASE_DIR / "bot" / "logs"
DB_DIR = BASE_DIR / "bot" / "database"

# ═══════════════════════════════════════════════════
# DEPLOYMENT MODE
# ═══════════════════════════════════════════════════
DEPLOYMENT_MODE = os.getenv("DEPLOYMENT_MODE", "local").lower()
IS_LOCAL = (DEPLOYMENT_MODE == "local")
IS_SERVER = (DEPLOYMENT_MODE == "server")

# Backward compatibility
APP_MODE = "LOCAL" if IS_LOCAL else "SERVER"

# ═══════════════════════════════════════════════════
# BROWSER
# ═══════════════════════════════════════════════════
BROWSER_HEADLESS = os.getenv("BROWSER_HEADLESS", "false").lower() == "true"
BROWSER_DEVTOOLS = os.getenv("BROWSER_DEVTOOLS", "false").lower() == "true"
CHROME_PATH = os.getenv("CHROME_PATH", "")

# Барои SERVER: ҳатман headless
if IS_SERVER and not BROWSER_HEADLESS:
    print("⚠️ WARNING: SERVER режим HEADLESS=false надорад! Автоматӣ ба true иваз мешавад.")
    BROWSER_HEADLESS = True

# Browser args
BROWSER_ARGS = [
    "--disable-blink-features=AutomationControlled",
    "--disable-dev-shm-usage",
    "--no-sandbox"
]

# ═══════════════════════════════════════════════════
# LOGGING
# ═══════════════════════════════════════════════════
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_TO_FILE = os.getenv("LOG_TO_FILE", "true").lower() == "true"
LOG_TO_CONSOLE = os.getenv("LOG_TO_CONSOLE", "true").lower() == "true"

# ═══════════════════════════════════════════════════
# PROXY
# ═══════════════════════════════════════════════════
class ProxyMode:
    """Режимҳои прокси"""
    AUTO = "auto"
    MANUAL = "manual"
    DISABLED = "disabled"

PROXY_MODE = os.getenv("PROXY_MODE", ProxyMode.AUTO).lower()
PROXY_CHECK_ENABLED = os.getenv("PROXY_CHECK_ENABLED", "true").lower() == "true"

# Барои LOCAL режими AUTO: прокси хомӯш
if IS_LOCAL and PROXY_MODE == ProxyMode.AUTO:
    PROXY_MODE = ProxyMode.DISABLED

# Барои SERVER режими DISABLED: огоҳӣ
if IS_SERVER and PROXY_MODE == ProxyMode.DISABLED:
    print("⚠️ WARNING: SERVER режим бе прокси! Тавсия мешавад PROXY_MODE=auto")

# ═══════════════════════════════════════════════════
# ERROR HANDLING
# ═══════════════════════════════════════════════════
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
RETRY_DELAY = int(os.getenv("RETRY_DELAY", "2"))

# ═══════════════════════════════════════════════════
# AUTOMATION  
# ═══════════════════════════════════════════════════
AUTO_REPLY_INTERVAL = int(os.getenv("AUTO_REPLY_INTERVAL", "60"))
ORDER_CHECK_INTERVAL = int(os.getenv("ORDER_CHECK_INTERVAL", "60"))

# ═══════════════════════════════════════════════════
# DATABASE
# ═══════════════════════════════════════════════════
DB_LITE = os.getenv("DB_LITE", "bot/database/playerok.db")

# Навигатсияи байни SQLite ва PostgreSQL
DB_TYPE = os.getenv("DB_TYPE", "sqlite").lower()
DB_POSTGRES_URL = os.getenv("DB_POSTGRES_URL", "postgresql+asyncpg://postgres:password@localhost/playerok_db")

# Сохти URL дуруст
if DB_TYPE == "postgres":
    DB_URL = DB_POSTGRES_URL
else:
    DB_URL = f"sqlite+aiosqlite:///{DB_LITE}"

# ═══════════════════════════════════════════════════
# BOT TOKEN
# ═══════════════════════════════════════════════════
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN дар .env нест!")


# ═══════════════════════════════════════════════════
# DISPLAY CONFIG (барои дебаг)
# ═══════════════════════════════════════════════════
def print_config():
    """Нишон додани конфигуратсияи ҷорӣ"""
    print("\n" + "="*60)
    print("⚙️  КОНФИГУРАТСИЯ")
    print("="*60)
    print(f"📍 Режим:           {DEPLOYMENT_MODE.upper()} ({APP_MODE})")
    print(f"🌐 Браузер:         {'Пинҳон' if BROWSER_HEADLESS else 'Намоён'}")
    print(f"📋 Логҳо:           {LOG_LEVEL} (File: {LOG_TO_FILE}, Console: {LOG_TO_CONSOLE})")
    print(f"🔌 Прокси:          {PROXY_MODE.upper()}")
    print(f"💾 База:            {DB_TYPE.upper()}")
    print("="*60 + "\n")
