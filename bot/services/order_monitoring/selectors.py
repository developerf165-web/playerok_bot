"""
CSS Селекторҳо барои саҳифаи фурӯшҳо
"""

# ═══════════════════════════════════════════════════
# URL
# ═══════════════════════════════════════════════════
ORDERS_URL = "https://playerok.com/orders"

# ═══════════════════════════════════════════════════
# СЕЛЕКТОРҲОИ ФУРӮШ
# ═══════════════════════════════════════════════════
ORDER_ITEM_SELECTOR = "[class*='order'], [class*='Order'], [data-testid*='order']"
ORDER_ID_SELECTOR = "[class*='order-id'], [data-order-id]"
BUYER_NAME_SELECTOR = "[class*='buyer'], [class*='customer'], [class*='user-name']"
PRODUCT_NAME_SELECTOR = "[class*='product'], [class*='item-name']"
AMOUNT_SELECTOR = "[class*='amount'], [class*='price'], [class*='sum']"
STATUS_SELECTOR = "[class*='status'], [class*='state']"

# ═══════════════════════════════════════════════════
# СЕЛЕКТОРҲОИ ЧАТҲО (барои муштариён)
# ═══════════════════════════════════════════════════
CHAT_ITEM_SELECTOR = "[class*='chat'], [class*='conversation']"
CUSTOMER_NAME_SELECTOR = "[class*='name'], [class*='username']"
LAST_MESSAGE_SELECTOR = "[class*='last-message'], [class*='preview']"
