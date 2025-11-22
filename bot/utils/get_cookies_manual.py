import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright


async def safe_goto(page, url):
    """
    Переход с большим timeout и защитой от ошибок
    """
    try:
        await page.goto(url, timeout=300000, wait_until="domcontentloaded")
        return True
    except Exception as e:
        print(f"⚠️ Первичная загрузка не удалась: {e}")
        print("🔄 Попытка повторного перехода...")
        try:
            await page.goto(url, timeout=300000, wait_until="domcontentloaded")
            return True
        except Exception as e2:
            print(f"❌ Вторая попытка также не удалась: {e2}")
            print("👉 Если браузер всё-таки открыл Playerok — просто войдите вручную.")
            return False


async def get_cookies_manually():
    print("=" * 60)
    print("🍪 СКРИПТ ДЛЯ РУЧНОГО ПОЛУЧЕНИЯ COOKIES PLAYEROK")
    print("=" * 60)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=['--disable-blink-features=AutomationControlled']
        )

        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='ru-RU',
        )

        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)

        page = await context.new_page()

        print("🌐 Открываю Playerok.com...")
        await safe_goto(page, "https://playerok.com/profile/auth")

        print("\n✋ Теперь ваша очередь!")
        print("Введите email -> получите код -> войдите полностью.")
        print("⚠️ Браузер НЕ закрывать!\n")

        input("Когда войдёте полностью – нажмите ENTER тут...")

        cookies = await context.cookies()
        if not cookies:
            print("❌ Cookies не найдены. Возможно, вы не вошли.")
            await browser.close()
            return

        cookies_file = Path("bot/saved_cookies.json")
        cookies_file.parent.mkdir(parents=True, exist_ok=True)

        with open(cookies_file, "w", encoding="utf-8") as f:
            json.dump(cookies, f, indent=2, ensure_ascii=False)

        print(f"\n✅ Cookies сохранены: {cookies_file.absolute()}")
        print(f"🍪 Всего cookies: {len(cookies)}")

        await browser.close()


async def main():
    try:
        await get_cookies_manually()
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")


if __name__ == "__main__":
    asyncio.run(main())
