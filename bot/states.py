"""
Состояния для FSM (Finite State Machine)
"""
from aiogram.fsm.state import State, StatesGroup


class AddAccountSG(StatesGroup):
    """Состояния для добавления аккаунта"""
    waiting_for_email = State()  # Ожидание ввода email
    waiting_for_code = State()   # Ожидание ввода кода верификации


class AddProxySG(StatesGroup):
    """Состояния для добавления прокси"""
    waiting_for_proxy = State()  # Ожидание данных прокси


class ConfigureAutoReplySG(StatesGroup):
    """Состояния для настройки авто-ответа"""
    waiting_for_account_select = State()  # Выбор аккаунта
    waiting_for_welcome_text = State()     # Ввод текста приветствия


class AddAutoItemSG(StatesGroup):
    """Состояния для добавления авто-товара"""
    waiting_for_trigger_word = State()  # Ввод ключевого слова
    waiting_for_item_name = State()     # Ввод названия товара
    waiting_for_keys = State()          # Ввод ключей/кодов


class ChatsSG(StatesGroup):
    """Состояния для управления чатами"""
    selected_account_id = State()  # Выбранный аккаунт
    waiting_for_message = State()  # Ожидание ввода сообщения для отправки


class StockSG(StatesGroup):
    """Состояния для управления складом"""
    waiting_name = State()  # Ожидание названия категории
    waiting_trigger = State()  # Ожидание триггера
    waiting_key_data = State()  # Ожидание данных товара
    selected_item_id = State()  # Выбранная категория
    waiting_delete_confirm = State()  # Подтверждение удаления