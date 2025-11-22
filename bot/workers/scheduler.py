import asyncio
from aiogram import Bot
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from config import BOT_TOKEN

from bot.database.engine import session_maker
from bot.database.models import Account, User
from bot.services.automation import process_one_account

SEMAPHORE = asyncio.Semaphore(2)

# Мо ботро инҷо месозем, то ба worker диҳем
bot = Bot(token=BOT_TOKEN)

async def worker_task(account_id):
    async with SEMAPHORE:
        async with session_maker() as session:
            # Аккаунт ва Проксиро мегирем
            result = await session.execute(
                select(Account).options(selectinload(Account.proxy)).where(Account.id == account_id)
            )
            account = result.scalar_one_or_none()
            
            if account and account.is_active:
                # Мо бояд донем, ки ин аккаунт моли кист (Admin ID), то ба ӯ смс нависем
                # Барои соддагӣ, мо аввалин истифодабарандаи базаро мегирем (Шумо)
                # Дар версияи мураккабтар, Account бояд user_id дошта бошад.
                # Ҳозир мо User-ро мекобем:
                user_res = await session.execute(select(User).limit(1))
                user = user_res.scalar_one_or_none()
                
                if user:
                    await process_one_account(account, session, bot, user.telegram_id)

async def start_scheduler():
    print("🚀 Background Worker бо огоҳиҳо (Notifications) оғоз шуд...")
    while True:
        try:
            async with session_maker() as session:
                result = await session.execute(select(Account).where(Account.is_active == True))
                accounts = result.scalars().all()
            
            if not accounts:
                # print("[Scheduler] Аккаунтҳои фаъол нест.") 
                pass
            else:
                tasks = [asyncio.create_task(worker_task(acc.id)) for acc in accounts]
                await asyncio.gather(*tasks)
            
            await asyncio.sleep(60) 

        except Exception as e:
            print(f"[Scheduler Error] {e}")
            await asyncio.sleep(10)