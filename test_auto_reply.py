"""
Скрипти санҷишӣ барои Auto-Reply
Санҷиши URL ва селекторҳо
"""
import asyncio
import sys
from pathlib import Path

# Илова кардани роҳ ба PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bot.utils.browser_manager import BrowserManager
from bot.utils.debug_logger import DebugLogger
from bot.services.auto_reply.selectors import PLAYEROK_CHAT_URL
from bot.services.auto_reply.logger import AutoReplyLogger


async def test_chat_page():
    """Санҷиши саҳифаи чат"""
    
    logger = AutoReplyLogger("TEST")
    
    logger.info("Оғози санҷиш...")
    
    try:
        # 1. Браузер оғоз кардан
        debug_logger = DebugLogger(user_id=999999, session_name="TEST")
        
        browser_mgr = BrowserManager(
            user_id=999999,  # Test user
            debug_logger=debug_logger,
            proxy=None
        )
        
        logger.info("Оғози браузер...")
        page = await browser_mgr.launch_browser(headless=False)  # Намоён барои дидан
        logger.success("Браузер оғоз шуд")
        
        # 2. Cookies бор кардан (аз БД)
        logger.info("Бор кардани cookies...")
        from bot.database.engine import session_maker
        from bot.database.requests import get_accounts
        from bot.utils.security import decrypt_data
        import json
        
        async with session_maker() as db_session:
            accounts = await get_accounts(db_session)
            if not accounts:
                logger.error("Ҳеҷ аккаунт дар БД нест! Аввал аккаунт илова кунед.")
                return
            
            # Аккаунти аввалинро истифода мебарем
            account = accounts[0]
            logger.info(f"Истифодаи аккаунт: {account.name}")
            
            # Cookies-ро decrypt мекунем
            cookies_json = decrypt_data(account.cookie_data)
            cookies = json.loads(cookies_json)
            
            # Cookies-ро ба браузер илова мекунем
            await page.context.add_cookies(cookies)
            logger.success(f"Cookies бор шуд: {len(cookies)} шт.")
        
        # 3. Ба саҳифаи чат рафтан
        logger.info(f"Рафтан ба: {PLAYEROK_CHAT_URL}")
        await page.goto(PLAYEROK_CHAT_URL, wait_until="networkidle", timeout=30000)
        logger.success("Саҳифа бор шуд")
        
        # 3. Интизор шудан барои дидан
        logger.info("Интизор шудан 10 сония барои дидани саҳифа...")
        await asyncio.sleep(10)
        
        # 4. Санҷиши селекторҳо
        logger.info("Санҷиши селекторҳо...")
        
        # Chat list
        chat_list = await page.query_selector(".chat-list, .chats-list, [class*='chat']")
        if chat_list:
            logger.success("✅ Рӯйхати чатҳо ёфт шуд")
        else:
            logger.warning("⚠️ Рӯйхати чатҳо ёфт нашуд")
        
        # Message input
        message_inputs = await page.query_selector_all(
            "textarea, input[type='text'], [contenteditable='true']"
        )
        if message_inputs:
            logger.success(f"✅ Майдонҳои паём ёфт шуд: {len(message_inputs)}")
        else:
            logger.warning("⚠️ Майдони паём ёфт нашуд")
        
        # 5. HTML-ро сабт кардан барои таҳлил
        html_content = await page.content()
        debug_dir = Path("bot/logs/html_debug")
        debug_dir.mkdir(parents=True, exist_ok=True)
        
        with open(debug_dir / "chat_page_test.html", "w", encoding="utf-8") as f:
            f.write(html_content)
        
        logger.success(f"HTML сабт шуд: {debug_dir / 'chat_page_test.html'}")
        
        # 6. Интизор шудан пеш аз пӯшидан
        logger.info("Интизор шудан 5 сония...")
        await asyncio.sleep(5)
        
        # 7. Браузер пӯшидан
        await browser_mgr.close()
        logger.success("Санҷиш анҷом шуд!")
        
        print("\n" + "="*60)
        print("✅ САНҶИШ МУВАФФАҚ!")
        print("="*60)
        print(f"📁 HTML файл: {debug_dir / 'chat_page_test.html'}")
        print("📋 Ин файлро кушоед ва селекторҳоро санҷед")
        print("="*60)
        
    except Exception as e:
        logger.error(f"Хатогӣ: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_chat_page())
