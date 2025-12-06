"""
📝 Logging Helper
Логгери универсалӣ барои ҳамаи файлҳо
"""


class SafeLogger:
    """Логгере ки ҳам бо browser_mgr ва ҳам бе он кор мекунад"""
    
    def __init__(self, browser_mgr=None):
        self.browser_mgr = browser_mgr
    
    def log(self, message: str, level: str = "info"):
        """
        Логинг бо қобилияти fallback
        
        Args:
            message: Паём
            level: "info", "warning", "error"
        """
        if self.browser_mgr and hasattr(self.browser_mgr, 'debug'):
            self.browser_mgr.debug.log_step(message, level=level)
        else:
            # Fallback: print
            print(f"[{level.upper()}] {message}")
