"""
Модуль с константами селекторов для чатов Playerok
Центральное место для всех CSS-селекторов
"""

# ═══════════════════════════════════════════════════════════
#  СЕЛЕКТОРЫ ДЛЯ НЕПРОЧИТАННЫХ ЧАТОВ
# ═══════════════════════════════════════════════════════════

UNREAD_CHAT_SELECTORS = [
    ".chat-item.unread",           # Класс unread
    ".chat-list-item.new",         # Класс new
    "[data-unread='true']",        # Атрибут data-unread
    ".chat-item .badge",           # Бейдж с количеством
    ".conversation.unread",        # Альтернативный класс
    ".chat-row.has-new-messages"   # Еще вариант
]

# ═══════════════════════════════════════════════════════════
#  СЕЛЕКТОРЫ ДЛЯ ПОЛЯ ВВОДА СООБЩЕНИЯ
# ═══════════════════════════════════════════════════════════

MESSAGE_INPUT_SELECTORS = [
    "textarea[placeholder*='Сообщение']",
    "textarea[placeholder*='Напишите']",
    "textarea.message-input",
    "input[type='text'].chat-input",
    "#message-input",
    "[data-role='message-input']",
    "textarea",  # Самый общий вариант
]

# ═══════════════════════════════════════════════════════════
#  СЕЛЕКТОРЫ ДЛЯ ИСХОДЯЩИХ СООБЩЕНИЙ (ПРОВЕРКА ДУБЛИКАТОВ)
# ═══════════════════════════════════════════════════════════

OUTGOING_MESSAGE_SELECTORS = [
    ".message.outgoing:last-child",    # Исходящее последнее
    ".chat-message.me:last-child",     # Мое сообщение
    "[data-own='true']:last-child",    # Атрибут data-own
    ".message-item.sent:last-child"    # Отправленное
]

# ═══════════════════════════════════════════════════════════
#  СЕЛЕКТОРЫ ДЛЯ КНОПКИ ОТПРАВКИ
# ═══════════════════════════════════════════════════════════

SEND_BUTTON_SELECTORS = [
    "button[type='submit']",
    "button.send-message",
    "[data-role='send-button']",
    ".chat-submit"
]

# ═══════════════════════════════════════════════════════════
#  СЕЛЕКТОРЫ ДЛЯ ПОИСКА ЧАТА
# ═══════════════════════════════════════════════════════════

CHAT_SEARCH_SELECTORS = [
    "input[placeholder*='Поиск']",
    "input[placeholder*='Search']",
    "input.search-input",
    "input[type='search']",
    "[data-role='chat-search']",
    "#chat-search"
]

# ═══════════════════════════════════════════════════════════
#  СЕЛЕКТОРЫ ДЛЯ РЕЗУЛЬТАТОВ ПОИСКА
# ═══════════════════════════════════════════════════════════

SEARCH_RESULT_SELECTORS = [
    ".search-result:first-child",
    ".chat-item:first-child",
    ".chat-list-item:first-child",
    "[data-chat]:first-child"
]

# ═══════════════════════════════════════════════════════════
#  СЕЛЕКТОРЫ ДЛЯ СПИСКА ЧАТОВ
# ═══════════════════════════════════════════════════════════

CHAT_LIST_SELECTORS = [
    ".chat-item",
    ".chat-list-item",
    ".conversation",
    "[data-chat-id]"
]

# ═══════════════════════════════════════════════════════════
#  URL-ы PLAYEROK
# ═══════════════════════════════════════════════════════════

PLAYEROK_CHAT_URL = "https://playerok.com/chat"
PLAYEROK_PROFILE_URL = "https://playerok.com/profile"
PLAYEROK_HISTORY_URL = "https://playerok.com/profile/history"
