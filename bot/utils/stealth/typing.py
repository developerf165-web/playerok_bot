"""
⌨️ Typing Actions
Функсияҳо барои навиштани "одамвор"
"""
import asyncio
import random
from playwright.async_api import Page


async def human_type(
    page: Page, 
    selector: str, 
    text: str, 
    delay_range: tuple = (0.05, 0.15)
):
    """
    Навиштани матн бо суръати одамӣ
    
    Args:
        page: Саҳифаи браузер
        selector: CSS селектор (агар None → қаблан фокус шуда бошад)
        text: Матне ки навишта мешавад
        delay_range: (min, max) вақти байни ҳарфҳо (сония)
    """
    # Агар селектор дода шуда бошад, аввал клик мекунем
    if selector:
        await page.click(selector)
        await asyncio.sleep(0.1)
    
    # Навишта мешавад ҳарф ба ҳарф
    for char in text:
        await page.keyboard.type(char)
        await asyncio.sleep(random.uniform(*delay_range))
