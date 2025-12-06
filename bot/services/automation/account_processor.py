"""
Главный процессор аккаунта - координатор всех операций
Объединяет все подмодули для обработки одного аккаунта
"""
from sqlalchemy.ext.asyncio import AsyncSession
from aiogram import Bot
from datetime import datetime

from bot.database.models import Account
from bot.utils.notify_admin import send_alert
from bot.services.automation.processor_1_browser import prepare_browser_with_cookies
from bot.services.automation.processor_2_check_auth import check_authorization_on_playerok
from bot.services.automation.orders_checker import check_orders_on_page
from bot.services.automation.auto_reply import check_chats_and_reply


import logging
# ... (imports)

async def process_one_account(
    account: Account, 
    session: AsyncSession, 
    bot: Bot, 
    user_telegram_id: int
):
    """
    Основная функция обработки аккаунта
    ...
    """
    logging.info(f"[{account.name}] [Account Processor] ##################################################")
    logging.info(f"[{account.name}] [Account Processor] # ОБРАБОТКА АККАУНТА: {account.name}")
    logging.info(f"[{account.name}] [Account Processor] ##################################################")
    
    browser = None
    
    try:
        # ЭТАП 1: ПОДГОТОВКА БРАУЗЕРА
        page, browser, context = await prepare_browser_with_cookies(account)
        
        if not page:
            logging.error(f"[{account.name}] [Account Processor] ❌ Не удалось подготовить браузер")
            return
        
        # ЭТАП 2: ПРОВЕРКА АВТОРИЗАЦИИ
        authorized, current_url = await check_authorization_on_playerok(
            page, 
            account.name
        )
        
        if not authorized:
            logging.warning(f"[{account.name}] [Account Processor] ❌ Аккаунт '{account.name}': Cookies истекли")
            
            # Деактивируем аккаунт
            account.is_active = False
            await session.commit()
            
            # Отправляем уведомление
            await send_alert(
                bot, 
                f"⚠️ <b>Аккаунт {account.name} отключен!</b>\n"
                f"Причина: Истекли Cookies. Обновите их.", 
                user_telegram_id
            )
            
            return
        
        logging.info(f"[{account.name}] [Account Processor] ✅ {account.name} Online")
        
        # ЭТАП 3: ПРОВЕРКА ПРОДАЖ
        logging.info(f"[{account.name}] [Account Processor] 📦 Запускаю проверку заказов...")
        
        await check_orders_on_page(
            page, 
            account, 
            session, 
            bot, 
            user_telegram_id
        )
        
        # ЭТАП 4: АВТООТВЕТЧИК
        # ═══════════════════════════════════════════════════════════
        
        if account.auto_reply_enabled and account.welcome_text:
            print(f"\n[Account Processor] 💬 Запускаю автоответчик...")
            
            await check_chats_and_reply(page, account)
        else:
            print(f"\n[Account Processor] ⏭️ Автоответчик выключен, пропускаю")
        
        # ═══════════════════════════════════════════════════════════
        #  ЭТАП 5: ОБНОВЛЕНИЕ ВРЕМЕНИ
        # ═══════════════════════════════════════════════════════════
        
        account.last_check = datetime.now()
        await session.commit()
        
        print(f"\n[Account Processor] ⏰ Время последней проверки обновлено")
        
        print(f"\n{'#'*70}")
        print(f"# ОБРАБОТКА ЗАВЕРШЕНА: {account.name}")
        print(f"{'#'*70}\n")
        
    except Exception as e:
        print(f"\n[Account Processor] 💥 КРИТИЧЕСКАЯ ОШИБКА!")
        print(f"[Account Processor]    └─ Аккаунт: {account.name}")
        print(f"[Account Processor]    └─ Тип: {type(e).__name__}")
        print(f"[Account Processor]    └─ Детали: {str(e)}")
        
        import traceback
        traceback.print_exc()
    
    finally:
        # Закрываем браузер
        if browser:
            print(f"\n[Account Processor] 🔄 Закрываю браузер...")
            await browser.close()
            print(f"[Account Processor] ✅ Браузер закрыт\n")

