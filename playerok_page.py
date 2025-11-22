from playwright.async_api import async_playwright
import asyncio

async def open_page(email):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # headless=False барои дидани браузер
        context = await browser.new_context()
        page = await context.new_page()

        try:
            # Переход на сайт
            await page.goto("https://playerok.com/login", timeout=60000)
            
            # Скриншот барои тафтиш
            await page.screenshot(path="page_screenshot.png")
            print("📸 Скриншот гирифта шуд: page_screenshot.png")
            
            # HTML-и саҳифаро гиред
            html_content = await page.content()
            with open("page_source.html", "w", encoding="utf-8") as f:
                f.write(html_content)
            print("📝 HTML саҳифа захира шуд: page_source.html")
            
            # Барои омӯзиш: кӯшиш ба ёфтани input
            email_visible = await page.is_visible("input[type='email']")
            print(f"✅ Поле email {'найдено' if email_visible else 'не найдено'}")

            # Агар хоҳед, метавонед ин ҷо тест кунед, ки тугмаи submit ҳаст ё не
            submit_visible = await page.is_visible("button[type='submit']")
            print(f"✅ Кнопка submit {'найдена' if submit_visible else 'не найдена'}")

        except Exception as e:
            import traceback
            print("❌ Ошибка браузера:")
            print(traceback.format_exc())
        finally:
            await browser.close()
            await p.stop()

# Тест
email = "example@email.com"
asyncio.run(open_page(email))
