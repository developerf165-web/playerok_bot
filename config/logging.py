"""
📋 Танзими Logging
Системаи марказии логинг барои тамоми бот
"""
import logging
import sys
from pathlib import Path
from config.settings import LOG_LEVEL, LOG_TO_FILE, LOG_TO_CONSOLE, LOGS_DIR


def setup_logging():
    """
    Танзими системаи логинг
    
    Фаъол мекунад:
    - Console handler (агар LOG_TO_CONSOLE=true)
    - File handler (агар LOG_TO_FILE=true)
    - Форматкунии ягона барои ҳамаи логҳо
    """
    
    # Сатҳи логинг
    level = getattr(logging, LOG_LEVEL, logging.INFO)
    
    # Handlers
    handlers = []
    
    # Console Handler
    if LOG_TO_CONSOLE:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        ))
        handlers.append(console_handler)
    
    # File Handler
    if LOG_TO_FILE:
        # Боварӣ ҳосил мекунем, ки директорияи логҳо вуҷуд дорад
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        
        log_file = LOGS_DIR / "bot.log"
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        ))
        handlers.append(file_handler)
    
    # Танзими асосӣ
    logging.basicConfig(
        level=level,
        handlers=handlers,
        force=True  # Override existing config
    )
    
    # Хомӯш кардани логҳои ношоям
    logging.getLogger("playwright").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    
    # Лог барои тасдиқ
    if LOG_TO_CONSOLE:
        print(f"✅ Logging танзим шуд: Сатҳ={LOG_LEVEL}, Console={'ON' if LOG_TO_CONSOLE else 'OFF'}, File={'ON' if LOG_TO_FILE else 'OFF'}")
