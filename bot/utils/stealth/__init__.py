"""
🎭 Stealth Utilities Package
Модуль барои ҳаракатҳои "одамвор" (Human-like actions)
"""
from bot.utils.stealth.typing import human_type
from bot.utils.stealth.clicking import smart_click, random_mouse_move
from bot.utils.stealth.delays import random_delay, human_pause

__all__ = [
    'human_type',
    'smart_click', 
    'random_mouse_move',
    'random_delay',
    'human_pause'
]
