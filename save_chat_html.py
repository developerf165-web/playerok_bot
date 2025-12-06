"""
Скрипти сабти HTML барои таҳлили саҳифаи чат
Саҳифаро дар якчанд файл сабт мекунад
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bot.utils.browser_manager import BrowserManager
from bot.utils.debug_logger import DebugLogger
from bot.database.engine import session_maker
from bot.database.requests import get_accounts
from bot.utils.security import decrypt_data
import json


async def save_chat_html():
    """Сабти HTML-и саҳифаи чат"""
    
    print("🔍 Оғози сабти HTML...")
    
    try:
        # 1. Браузер оғоз кардан
        debug_logger = DebugLogger(user_id=999999, session_name="HTML_CAPTURE")
        browser_mgr = BrowserManager(
            user_id=999999,
            debug_logger=debug_logger,
            proxy=None
        )
        
        print("🚀 Оғози браузер...")
        page = await browser_mgr.launch_browser(headless=False)
        
        # 2. Cookies бор кардан
        print("🍪 Бор кардани cookies...")
        async with session_maker() as db_session:
            accounts = await get_accounts(db_session)
            if not accounts:
                print("❌ Ҳеҷ аккаунт дар БД нест!")
                return
            
            account = accounts[0]
            print(f"✅ Истифодаи аккаунт: {account.name}")
            
            cookies_json = decrypt_data(account.cookie_data)
            cookies = json.loads(cookies_json)
            await page.context.add_cookies(cookies)
            print(f"✅ Cookies бор шуд: {len(cookies)} шт.")
        
        # 3. Ба саҳифаи чат рафтан
        print("🌐 Рафтан ба саҳифаи чат...")
        await page.goto("https://playerok.com/chats", wait_until="domcontentloaded", timeout=15000)
        print("✅ Саҳифа бор шуд!")
        
        # 4. Интизор шудан барои бор шудани пурра
        print("⏳ Интизор шудан 5 сония...")
        await asyncio.sleep(5)
        
        # 5. HTML-ро сабт кардан
        print("💾 Сабти HTML...")
        html_content = await page.content()
        
        # Директория барои HTML
        html_dir = Path("bot/logs/html_debug/chat_analysis")
        html_dir.mkdir(parents=True, exist_ok=True)
        
        # 5.1. HTML-и пурра
        full_html = html_dir / "chat_page_full.html"
        with open(full_html, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"✅ HTML-и пурра: {full_html}")
        
        # 5.2. Рӯйхати чатҳо
        chat_list = await page.query_selector_all("[class*='chat'], [class*='conversation'], [class*='message-list']")
        if chat_list:
            chat_html = "\n\n".join([await elem.inner_html() for elem in chat_list[:5]])  # Аввалин 5
            with open(html_dir / "chat_list.html", "w", encoding="utf-8") as f:
                f.write(chat_html)
            print(f"✅ Рӯйхати чатҳо: {html_dir / 'chat_list.html'}")
        
        # 5.3. Майдонҳои input
        inputs = await page.query_selector_all("input, textarea")
        if inputs:
            input_html = "\n\n".join([await elem.evaluate("el => el.outerHTML") for elem in inputs])
            with open(html_dir / "inputs.html", "w", encoding="utf-8") as f:
                f.write(input_html)
            print(f"✅ Майдонҳои input: {html_dir / 'inputs.html'}")
        
        # 5.4. Тугмаҳо
        buttons = await page.query_selector_all("button")
        if buttons:
            button_html = "\n\n".join([await elem.evaluate("el => el.outerHTML") for elem in buttons[:20]])  # Аввалин 20
            with open(html_dir / "buttons.html", "w", encoding="utf-8") as f:
                f.write(button_html)
            print(f"✅ Тугмаҳо: {html_dir / 'buttons.html'}")
        
        # 6. Screenshot
        screenshot_path = html_dir / "chat_page_screenshot.png"
        await page.screenshot(path=str(screenshot_path), full_page=True)
        print(f"📸 Screenshot: {screenshot_path}")
        
        # 7. Интизор шудан барои дидан
        print("\n⏳ Интизор шудан 10 сония барои дидани саҳифа...")
        print("   Шумо метавонед дастӣ саҳифаро санҷед")
        await asyncio.sleep(10)
        
        # 8. Браузер пӯшидан
        await browser_mgr.close()
        
        print("\n" + "="*60)
        print("✅ АНҶОМ!")
        print("="*60)
        print(f"📁 Файлҳо дар: {html_dir}")
        print("   - chat_page_full.html")
        print("   - chat_list.html")
        print("   - inputs.html")
        print("   - buttons.html")
        print("   - chat_page_screenshot.png")
        print("="*60)
        
    except Exception as e:
        print(f"❌ Хатогӣ: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(save_chat_html())
