"""
⏱️ Delay Functions
Функсияҳо барои вақфаҳои тасодуфӣ
"""
import asyncio
import random


async def random_delay(min_sec: float = 0.1, max_sec: float = 0.3):
    """Вақфаи тасодуфӣ"""
    await asyncio.sleep(random.uniform(min_sec, max_sec))


async def human_pause():
    """Вақфаи "одамӣ" (0.5-2 сония)"""
    await asyncio.sleep(random.uniform(0.5, 2.0))
