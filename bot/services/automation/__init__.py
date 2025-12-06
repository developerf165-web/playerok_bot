"""
Модуль автоматизации работы с Playerok
Разделен на подмодули для удобства поддержки на сервере

Структура:
- delivery.py - автоматическая доставка товаров
- orders_checker.py - проверка новых заказов
- auto_reply.py - авто-ответчик в чатах
- account_processor.py - главная функция обработки аккаунта
"""
from bot.services.automation.delivery import deliver_goods
from bot.services.automation.orders_checker import check_orders_on_page
from bot.services.automation.auto_reply import check_chats_and_reply
from bot.services.automation.account_processor import process_one_account

__all__ = [
    'deliver_goods',
    'check_orders_on_page',
    'check_chats_and_reply',
    'process_one_account',
]



