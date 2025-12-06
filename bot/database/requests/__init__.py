"""
Модуль для работы с базой данных
Разделен на подмодули для удобства поддержки на сервере

Структура:
- users.py - работа с пользователями
- accounts.py - работа с аккаунтами (с шифрованием cookies)
- orders.py - работа с заказами
- proxies.py - работа с прокси
- stock.py - работа со складом (авто-выдача)
- stats.py - статистика
"""

# Импортируем все функции для обратной совместимости
from bot.database.requests.users import add_user, get_user
from bot.database.requests.accounts import (
    add_account,
    get_accounts,
    get_account_by_id,
    update_account_status,
    update_account_settings
)
from bot.database.requests.orders import (
    add_order,
    get_orders,
    update_order_status
)
from bot.database.requests.proxies import (
    add_proxy,
    get_proxies,
    delete_proxy
)
from bot.database.requests.stock import (
    add_auto_item,
    get_auto_items,
    get_auto_item_by_id,
    delete_auto_item,
    get_goods_list,
    get_keys_by_item,
    delete_key,
    add_auto_key,
    add_key,
    get_unused_key,
    fetch_valid_key
)
from bot.database.requests.stats import get_user_stats

__all__ = [
    # Пользователи
    'add_user',
    'get_user',
    # Аккаунты
    'add_account',
    'get_accounts',
    'get_account_by_id',
    'update_account_status',
    'update_account_settings',
    # Заказы
    'add_order',
    'get_orders',
    'update_order_status',
    # Прокси
    'add_proxy',
    'get_proxies',
    'delete_proxy',
    # Склад
    'add_auto_item',
    'get_auto_items',
    'get_auto_item_by_id',
    'delete_auto_item',
    'get_goods_list',
    'get_keys_by_item',
    'delete_key',
    'add_auto_key',
    'add_key',
    'get_unused_key',
    'fetch_valid_key',
    # Статистика
    'get_user_stats',
]

