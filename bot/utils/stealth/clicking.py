"""
🖱️ Clicking Actions
Функсияҳо барои клики "одамвор"
"""
import asyncio
import random
from playwright.async_api import Page


async def random_mouse_move(page: Page):
    """Ҳаракати тасодуфии муш"""
    x = random.randint(100, 500)
    y = random.randint(100, 400)
    await page.mouse.move(x, y, steps=random.randint(5, 15))
    await asyncio.sleep(random.uniform(0.05, 0.15))


async def smart_click(page: Page, selector: str):
    """
    Клики "одамвор" бо ҳаракати муш
    
    Args:
        page: Саҳифаи браузер
        selector: CSS селектор
    """
    # Интизори элемент
    element = await page.wait_for_selector(selector, state="visible", timeout=10000)
    
    # Ҳаракати муш ба марказ
    box = await element.bounding_box()
    if box:
        # Нуқтаи тасодуфӣ дар дохили элемент
        x = box["x"] + random.uniform(5, box["width"] - 5)
        y = box["y"] + random.uniform(5, box["height"] - 5)
        
        # Ҳаракат
        await page.mouse.move(x, y, steps=random.randint(5, 15))
        await asyncio.sleep(random.uniform(0.1, 0.3))
        
        # Клик (down + up барои воқеъӣ будан)
        await page.mouse.down()
        await asyncio.sleep(random.uniform(0.05, 0.15))
        await page.mouse.up()
    else:
        # Fallback: клики оддӣ
        await element.click()
