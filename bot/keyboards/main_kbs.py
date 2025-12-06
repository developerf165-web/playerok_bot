from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder

def get_main_menu():
    """
    Главное меню бота
    
    Структура кнопок:
    Ряд 1: Профиль, Заказы
    Ряд 2: Аккаунты, Чаты
    Ряд 3: Прокси, Статистика
    Ряд 4: Склад, Настройки
    Ряд 5: Справка, Поддержка
    """
    builder = ReplyKeyboardBuilder()
    
    # Ряд 1 - Основная информация
    builder.add(KeyboardButton(text="👤 Профиль"))
    builder.add(KeyboardButton(text="📦 Заказы"))
    
    # Ряд 2 - Управление аккаунтами и чатами
    builder.add(KeyboardButton(text="🔑 Мои аккаунты"))
    builder.add(KeyboardButton(text="💬 Чаты"))
    
    # Ряд 3 - Прокси и статистика
    builder.add(KeyboardButton(text="🌐 Мои прокси"))
    builder.add(KeyboardButton(text="📊 Статистика"))
    
    # Ряд 4 - Склад и настройки
    builder.add(KeyboardButton(text="📦 Склад"))
    builder.add(KeyboardButton(text="⚙️ Настройки"))
    
    # Ряд 5 - Помощь и поддержка
    builder.add(KeyboardButton(text="ℹ️ Справка"))
    builder.add(KeyboardButton(text="📞 Поддержка"))

    # Настройка расположения (по 2 кнопки в ряд)
    builder.adjust(2, 2, 2, 2, 2)
    
    return builder.as_markup(
        resize_keyboard=True, 
        input_field_placeholder="Выберите действие..."
    )