"""
Модуль для управления складом (авто-выдача товаров)
Разделен на подмодули для удобства поддержки

Структура:
- menu.py - главное меню и просмотр категорий
- create_category.py - создание категорий
- add_product.py - добавление товаров
- delete_category.py - удаление категорий
- view_products.py - просмотр товаров
"""
from aiogram import Router

from bot.handlers.stock_mgmt.menu import router as menu_router
from bot.handlers.stock_mgmt.create_category import router as create_router
from bot.handlers.stock_mgmt.add_product import router as add_product_router
from bot.handlers.stock_mgmt.delete_category import router as delete_router
from bot.handlers.stock_mgmt.view_products import router as view_router

router = Router()

# Объединяем все роутеры
router.include_router(menu_router)
router.include_router(create_router)
router.include_router(add_product_router)
router.include_router(delete_router)
router.include_router(view_router)

__all__ = ['router']



