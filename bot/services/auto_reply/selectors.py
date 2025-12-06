"""
CSS Селекторҳо барои Playerok
Ҳамаи селекторҳо дар як ҷой
"""

# ═══════════════════════════════════════════════════
# ЧАТҲО (Chats)
# ═══════════════════════════════════════════════════
CHAT_LIST_SELECTOR = ".chat-list"
UNREAD_CHAT_SELECTOR = ".chat-item.unread"
CHAT_LINK_SELECTOR = "a.chat-link"

# ═══════════════════════════════════════════════════
# ПАЁМҲО (Messages)
# ═══════════════════════════════════════════════════
MESSAGE_INPUT_SELECTORS = [
    "textarea[name='message']",
    "textarea[placeholder*='Сообщение']",
    "textarea.message-input",
    "#message-input"
]

SEND_BUTTON_SELECTORS = [
    "button[type='submit']",
    "button.send-button",
    "button[aria-label*='Отправить']"
]

LAST_MESSAGE_SELECTOR = ".message:last-child"
OUTGOING_MESSAGE_SELECTOR = ".message.outgoing"

# ═══════════════════════════════════════════════════
# URL
# ═══════════════════════════════════════════════════
PLAYEROK_CHAT_URL = "https://playerok.com/chats"  # ✅ Дуруст (бо 's')
