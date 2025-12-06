"""
Логгери махсус барои Auto-Reply
Барои ҳар аккаунт логгери алоҳида
"""
import logging
from config.settings import LOG_LEVEL


class AutoReplyLogger:
    """Логгере ки номи аккаунтро ба ҳар паём илова мекунад"""
    
    def __init__(self, account_name: str):
        self.logger = logging.getLogger(f"AutoReply.{account_name}")
        self.account_name = account_name
    
    def debug(self, message: str):
        """Логҳои муфассал (DEBUG)"""
        self.logger.debug(f"[{self.account_name}] {message}")
    
    def info(self, message: str):
        """Маълумоти умумӣ (INFO)"""
        self.logger.info(f"[{self.account_name}] 💬 {message}")
    
    def warning(self, message: str):
        """Огоҳиҳо (WARNING)"""
        self.logger.warning(f"[{self.account_name}] ⚠️ {message}")
    
    def error(self, message: str):
        """Хатогиҳо (ERROR)"""
        self.logger.error(f"[{self.account_name}] ❌ {message}")
    
    def success(self, message: str):
        """Паёмҳои муваффақ"""
        self.logger.info(f"[{self.account_name}] ✅ {message}")
