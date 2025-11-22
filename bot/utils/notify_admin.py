# bot/utils/notify_admin.py

from aiogram import Bot
from aiogram.enums import ParseMode
import asyncio

# Функсияи умумӣ барои фиристодани огоҳӣ ба админ
async def send_alert(bot: Bot, message: str, user_telegram_id: int):
    """
    Фиристодани паём ба Telegram админ.

    :param bot: объект Bot аз aiogram
    :param message: матни паём
    :param user_telegram_id: ID Telegram админ
    """
    try:
        await bot.send_message(
            chat_id=user_telegram_id,
            text=message,
            parse_mode=ParseMode.HTML
        )
        print(f"[Alert] ✅ Оповещение отправлено администратору.")
    except Exception as e:
        print(f"[Alert] ❌ Ошибка при отправке уведомления: {e}")


# Агар хоҳед, метавонед ин функсияро синхронӣ низ истифода кунед
def send_alert_sync(bot: Bot, message: str, user_telegram_id: int):
    """
    Версия синхронӣ барои скриптҳои asyncio.
    """
    asyncio.run(send_alert(bot, message, user_telegram_id))
