"""
Логикаи асосии Order Monitoring
Назорати фурӯшҳо ва огоҳиҳо
"""
import asyncio
import logging
import json
from sqlalchemy.ext.asyncio import AsyncSession
from aiogram import Bot
from bot.database.requests.accounts import get_accounts
from bot.database.requests.orders import add_order, order_exists
from bot.utils.browser_manager import BrowserManager
from bot.utils.debug_logger import DebugLogger
from bot.services.order_monitoring.order_parser import get_orders_list
from bot.services.order_monitoring.notification import send_order_notification
from bot.services.order_monitoring.logger import OrderLogger
from bot.utils.security import decrypt_data


async def process_account_orders(account, session: AsyncSession, bot: Bot):
    """
    Санҷиши фурӯшҳо барои як аккаунт
    
    Args:
        account: Модели аккаунт
        session: Сессияи БД
        bot: Бот барои огоҳиҳо
    """
    logger = OrderLogger(account.name)
    
    logger.info("Оғози санҷиши фурӯшҳо...")
    
    browser_mgr = None
    
    try:
        # 1. Браузер оғоз кардан
        debug_logger = DebugLogger(
            user_id=account.user_id,
            session_name=f"Orders_{account.name}"
        )
        
        browser_mgr = BrowserManager(
            user_id=account.user_id,
            debug_logger=debug_logger,
            proxy=None  # TODO: Proxy support
        )
        
        page = await browser_mgr.launch_browser(headless=True)
        logger.success("Браузер оғоз шуд")
        
        # 2. Cookies бор кардан
        logger.debug("Бор кардани cookies...")
        cookies_json = decrypt_data(account.cookie_data)
        cookies = json.loads(cookies_json)
        await page.context.add_cookies(cookies)
        logger.debug(f"Cookies бор шуд: {len(cookies)} шт.")
        
        # 3. Гирифтани фурӯшҳо
        orders = await get_orders_list(page, logger)
        
        if not orders:
            logger.info("Фурӯшҳои нав нестанд")
            return
        
        # 4. Санҷиш: Оё фурӯшҳои нав ҳастанд?
        new_orders_count = 0
        
        for order in orders:
            # Санҷиш: Оё дар БД ҳаст?
            exists = await order_exists(session, order["order_id"])
            
            if not exists:
                # Сабт дар БД
                await add_order(
                    session,
                    account_id=account.id,
                    order_id_site=order["order_id"],
                    title=order["product"],
                    price=order["amount"],
                    buyer_name=order["buyer"]
                )
                
                # Огоҳӣ ба Telegram
                await send_order_notification(bot, account.user_id, order)
                
                logger.success(f"Фурӯши нав: {order['order_id']}")
                new_orders_count += 1
        
        if new_orders_count == 0:
            logger.info("Фурӯшҳои нав нестанд")
        else:
            logger.success(f"Сабт шуд {new_orders_count} фурӯши нав")
        
        # 5. Браузер пӯшидан
        if browser_mgr and browser_mgr.browser:
            await browser_mgr.browser.close()
            logger.debug("Браузер пӯшида шуд")
        
    except Exception as e:
        logger.error(f"Хатогии умумӣ: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Браузер пӯшидан
        if browser_mgr and browser_mgr.browser:
            try:
                await browser_mgr.browser.close()
            except:
                pass


async def start_order_monitoring(session: AsyncSession, bot: Bot):
    """
    Оғози мониторинги фурӯшҳо
    
    Ин функсия дар loop кор мекунад ва ҳар 5 дақиқа
    ҳамаи аккаунтҳоро санҷида, фурӯшҳои навро меёбад.
    
    Args:
        session: Сессияи БД
        bot: Бот барои огоҳиҳо
    """
    logging.info("📦 Order Monitoring оғоз шуд")
    
    while True:
        try:
            # Ҳамаи аккаунтҳоро гирифтан
            accounts = await get_accounts(session)
            
            # Барои ҳар аккаунт санҷиш
            for account in accounts:
                if account.is_active:
                    await process_account_orders(account, session, bot)
            
            # Интизор шудан то давраи навбатӣ (5 дақиқа)
            logging.info("⏳ Интизор шудан 5 дақиқа...")
            await asyncio.sleep(300)
            
        except Exception as e:
            logging.error(f"❌ Хатогӣ дар Order Monitoring: {e}")
            await asyncio.sleep(60)
