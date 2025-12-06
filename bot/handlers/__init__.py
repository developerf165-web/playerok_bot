"""
Handlers package - модули корбарони бот
Дар ин пакет ҳамаи handlers ва роутерҳои бот ҷой доранд
"""

from . import (
    user_commands,
    proxy_mgmt,
    navigation,
    stock_mgmt,
    settings_mgmt,
    orders_mgmt,
    chats_mgmt,
    stats_mgmt
)

__all__ = [
    'user_commands',
    'proxy_mgmt',
    'navigation',
    'stock_mgmt',
    'settings_mgmt',
    'orders_mgmt',
    'chats_mgmt',
    'stats_mgmt',
    'account_mgmt'
]
