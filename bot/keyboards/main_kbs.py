from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder

def get_main_menu():
    builder = ReplyKeyboardBuilder()
    
    # Қатори 1
    builder.add(KeyboardButton(text="👤 Профиль"))
    builder.add(KeyboardButton(text="📦 Заказы"))
    
    # Қатори 2
    builder.add(KeyboardButton(text="🔑 Мои аккаунты"))
    builder.add(KeyboardButton(text="💬 Чаты"))
    
    # Қатори 3
    builder.add(KeyboardButton(text="🌐 Мои прокси"))
    builder.add(KeyboardButton(text="📊 Статистика"))
    
    # Қатори 4
    builder.add(KeyboardButton(text="⚙️ Настройки"))

    # Танзими ҷойгиршавӣ (2 тугма дар як қатор, охирин 1-то)
    builder.adjust(2, 2, 2, 1)
    
    return builder.as_markup(
        resize_keyboard=True, 
        input_field_placeholder="Менюи асосӣ"
    )