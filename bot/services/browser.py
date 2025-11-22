import json
import asyncio
from playwright.async_api import async_playwright, BrowserContext, Page

class BrowserManager:
    """
    Класс для управления браузером (Playwright).
    Отвечает за запуск, настройку прокси и сохранение cookies.
    """
    
    def __init__(self, proxy_url: str = None):
        """
        :param proxy_url: Строка прокси (например, 'http://user:pass@ip:port')
        """
        self.proxy_server = None
        self.proxy_auth = None
        
        # Парсинг прокси для Playwright, если он есть
        if proxy_url:
            # Пример простой обработки (нужно адаптировать под формат твоих прокси)
            from urllib.parse import urlparse
            parsed = urlparse(proxy_url)
            self.proxy_server = f"{parsed.scheme}://{parsed.hostname}:{parsed.port}"
            if parsed.username and parsed.password:
                self.proxy_auth = {"username": parsed.username, "password": parsed.password}

    async def get_cookies_via_login(self, email: str, code_callback) -> str:
        """
        Сценарий логина:
        1. Открывает браузер.
        2. Вводит email.
        3. Ждет, пока пользователь введет код в Telegram (через callback).
        4. Вводит код на сайте.
        5. Возвращает cookies (JSON).
        """
        async with async_playwright() as p:
            # Запуск браузера (headless=True, чтобы не открывать окно на сервере)
            browser = await p.chromium.launch(headless=True)
            
            # Настройка контекста (User-Agent, Proxy)
            context_args = {
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            
            if self.proxy_server:
                context_args["proxy"] = {"server": self.proxy_server}
                if self.proxy_auth:
                    context_args["proxy"]["username"] = self.proxy_auth["username"]
                    context_args["proxy"]["password"] = self.proxy_auth["password"]

            context: BrowserContext = await browser.new_context(**context_args)
            page: Page = await context.new_page()

            try:
                # 1. Переход на сайт (пример URL, замени на реальный login url Playerok)
                print(f"[Browser] Открываю Playerok для {email}...")
                await page.goto("https://playerok.com/login", timeout=60000)
                
                # 2. Логика ввода Email (селекторы нужно взять с реального сайта)
                # Это пример! Нужно найти реальный селектор input'а
                await page.fill("input[type='email']", email) 
                await page.click("button[type='submit']") # Кнопка "Далее"
                
                # 3. Ожидание поля ввода кода
                print("[Browser] Жду поле ввода кода...")
                await page.wait_for_selector("input[name='code']", timeout=10000)

                # 4. Просим пользователя (через бота) ввести код
                # code_callback - это функция, которая "заморозит" браузер и спросит код у юзера
                auth_code = await code_callback() 
                
                # 5. Ввод кода
                await page.fill("input[name='code']", auth_code)
                await page.click("button[type='submit']") # Кнопка подтверждения
                
                # 6. Ожидание загрузки профиля (проверка успешного входа)
                await page.wait_for_url("**/profile", timeout=20000)
                
                # 7. Сохранение куки
                cookies = await context.cookies()
                print("[Browser] Успешный вход! Куки получены.")
                return json.dumps(cookies)

            except Exception as e:
                print(f"[Browser Error] {e}")
                raise e
            finally:
                await browser.close()

    async def validate_cookies(self, cookies_json: str) -> bool:
        """
        Проверка валидности куки (живые они или нет).
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            
            # Загружаем куки
            cookies = json.loads(cookies_json)
            await context.add_cookies(cookies)
            
            page = await context.new_page()
            try:
                await page.goto("https://playerok.com/profile", timeout=30000)
                # Если нас не перекинуло на логин - значит куки валидны
                if "login" not in page.url:
                    return True
                return False
            except:
                return False
            finally:
                await browser.close()