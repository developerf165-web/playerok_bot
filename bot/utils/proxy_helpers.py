"""
Утилиты для работы с прокси
Вспомогательные функции для форматирования и валидации
"""
from typing import Tuple, Optional


def parse_proxy_string(proxy_data: str) -> Tuple[str, Optional[str]]:
    """
    Парсинг строки прокси
    
    Args:
        proxy_data: Строка вида "ip:port:user:pass" или "ip:port"
    
    Returns:
        (ip_port, auth) где auth может быть None
        
    Raises:
        ValueError: Если формат неверный
    """
    if ":" not in proxy_data:
        raise ValueError("Неверный формат! Используйте ip:port или ip:port:user:pass")
    
    parts = proxy_data.split(":")
    
    if len(parts) < 2:
        raise ValueError("Минимум нужно ip:port")
    
    ip_port = f"{parts[0]}:{parts[1]}"
    auth = f"{parts[2]}:{parts[3]}" if len(parts) >= 4 else None
    
    return ip_port, auth


def format_proxy_info(ip_port: str, auth: Optional[str]) -> str:
    """
    Форматирование информации о прокси для отображения
    
    Args:
        ip_port: IP:порт
        auth: Данные авторизации (может быть None)
    
    Returns:
        Отформатированная строка
    """
    text = f"🌐 <code>{ip_port}</code>\n"
    text += f"{'🔐 С авторизацией' if auth else '🔓 Без авторизации'}"
    return text


def validate_proxy_format(proxy_data: str) -> bool:
    """
    Быстрая проверка формата прокси
    
    Args:
        proxy_data: Строка для проверки
    
    Returns:
        True если формат корректный
    """
    parts = proxy_data.split(":")
    
    # Должно быть либо 2 части (ip:port), либо 4 (ip:port:user:pass)
    if len(parts) not in [2, 4]:
        return False
    
    # Проверяем, что порт - число
    try:
        port = int(parts[1])
        if not (1 <= port <= 65535):
            return False
    except (ValueError, IndexError):
        return False
    
    return True


def create_proxy_display_text(proxies, accounts) -> str:
    """
    Создание текста для отображения списка прокси
    
    Args:
        proxies: Список прокси
        accounts: Список аккаунтов
    
    Returns:
        Отформатированный текст
    """
    text = ""
    
    for p in proxies:
        # Проверяем, используется ли прокси
        used_by = [acc.name for acc in accounts if acc.proxy_id == p.id]
        status = "🟢 Используется" if used_by else "⚪ Свободен"
        
        text += f"{status} <b>{p.ip_port}</b>\n"
        
        if used_by:
            text += f"   └─ Аккаунты: {', '.join(used_by)}\n"
        
        text += "\n"
    
    return text
