"""
Огоҳиҳо ба Telegram
Фиристодани огоҳӣ дар бораи фурӯшҳои нав
"""
from aiogram import Bot
from bot.locales.ru import NEW_ORDER_NOTIFICATION
from datetime import datetime


async def send_order_notification(bot: Bot, user_id: int, order_data: dict):
    """
    Фиристодани огоҳӣ дар бораи фурӯши нав
    
    Args:
        bot: Бот
        user_id: ID корбар дар Telegram
        order_data: Маълумоти фурӯш
    """
    try:
        message = NEW_ORDER_NOTIFICATION.format(
            buyer=order_data["buyer"],
            product=order_data["product"],
            amount=order_data["amount"],
            time=datetime.now().strftime("%H:%M:%S"),
            order_url=order_data["url"]
        )
        
        await bot.send_message(
            user_id,
            message,
            parse_mode="HTML",
            disable_web_page_preview=True
        )
        
    except Exception as e:
        print(f"Хатогӣ дар фиристодани огоҳӣ: {e}")
