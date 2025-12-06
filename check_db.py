"""
Санҷиши БД - Нишон додани аккаунтҳо
"""
import asyncio
from bot.database.engine import session_maker
from bot.database.requests import get_accounts


async def check_db():
    async with session_maker() as session:
        accounts = await get_accounts(session)
        
        print(f"\n📊 Аккаунтҳо дар БД: {len(accounts)}\n")
        
        for acc in accounts:
            print(f"👤 {acc.name}")
            print(f"   User ID: {acc.user_id}")
            print(f"   Cookie (аввал 50): {acc.cookie_data[:50]}...")
            print(f"   Фаъол: {'✅' if acc.is_active else '❌'}")
            print()


if __name__ == "__main__":
    asyncio.run(check_db())
