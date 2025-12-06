"""
Config package
Экспорти ҳамаи танзимот
"""
from config.settings import (
    # Paths
    BASE_DIR,
    LOGS_DIR,
    DB_DIR,
    
    # Deployment
    DEPLOYMENT_MODE,
    IS_LOCAL,
    IS_SERVER,
    APP_MODE,
    
    # Browser
    BROWSER_HEADLESS,
    BROWSER_DEVTOOLS,
    BROWSER_ARGS,
    CHROME_PATH,
    
    # Logging
    LOG_LEVEL,
    LOG_TO_FILE,
    LOG_TO_CONSOLE,
    
    # Proxy
    ProxyMode,
    PROXY_MODE,
    PROXY_CHECK_ENABLED,
    
    # Error Handling
    MAX_RETRIES,
    RETRY_DELAY,
    
    # Automation
    AUTO_REPLY_INTERVAL,
    ORDER_CHECK_INTERVAL,
    
    # Database
    DB_TYPE,
    DB_LITE,
    DB_POSTGRES_URL,
    DB_URL,
    
    # Bot
    BOT_TOKEN,
    
    # Functions
    print_config
)

# Барои мувофиқати қадима
REQUIRE_PROXY = PROXY_CHECK_ENABLED
CHECK_PROXY_BEFORE_START = PROXY_CHECK_ENABLED

__all__ = [
    'BASE_DIR', 'LOGS_DIR', 'DB_DIR',
    'DEPLOYMENT_MODE', 'IS_LOCAL', 'IS_SERVER', 'APP_MODE',
    'BROWSER_HEADLESS', 'BROWSER_DEVTOOLS', 'BROWSER_ARGS', 'CHROME_PATH',
    'LOG_LEVEL', 'LOG_TO_FILE', 'LOG_TO_CONSOLE',
    'ProxyMode', 'PROXY_MODE', 'PROXY_CHECK_ENABLED',
    'MAX_RETRIES', 'RETRY_DELAY',
    'AUTO_REPLY_INTERVAL', 'ORDER_CHECK_INTERVAL',
    'DB_TYPE', 'DB_LITE', 'DB_POSTGRES_URL', 'DB_URL',
    'BOT_TOKEN',
    'print_config',
    'REQUIRE_PROXY', 'CHECK_PROXY_BEFORE_START'
]
