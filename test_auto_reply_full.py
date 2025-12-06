"""
Санҷиши пурраи Auto-Reply
Скрипт барои санҷиши функсионалии Auto-Reply
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from bot.database.engine import session_maker
from bot.services.auto_reply.core import process_account_auto_reply
from bot.database.requests.accounts import get_accounts


async def test_auto_reply():
    """Санҷиши Auto-Reply"""
    
    print("="*60)
    print("🤖 САНҶИШИ AUTO-REPLY")
    print("="*60)
    print()
    
    print("⚠️  ШАРТҲО:")
    print("   1. Аккаунт дар БД бояд бошад")
    print("   2. auto_reply_enabled = True")
    print("   3. welcome_text танзим шуда бошад")
    print()
    print("Барои танзим:")
    print("   /auto_reply_on <аккаунт>")
    print("   /set_welcome <аккаунт>")
    print()
    print("-"*60)
    print()
    
    async with session_maker() as session:
        # Гирифтани ҳамаи аккаунтҳо
        accounts = await get_accounts(session)
        
        if not accounts:
            print("❌ Ҳеҷ аккаунт дар БД нест!")
            print("   Аввал аккаунт илова кунед: python main.py")
            return
        
        print(f"📋 Аккаунтҳо дар БД: {len(accounts)}\n")
        
        # Нишон додани статус
        for acc in accounts:
            status = "🟢 Фаъол" if acc.auto_reply_enabled else "🔴 Ғайрифаъол"
            welcome = acc.welcome_text[:30] + "..." if acc.welcome_text else "❌ Нест"
            
            print(f"👤 {acc.name}")
            print(f"   Auto-Reply: {status}")
            print(f"   Матн: {welcome}")
            print()
        
        # Санҷиши аккаунтҳои фаъол
        active_accounts = [a for a in accounts if a.auto_reply_enabled]
        
        if not active_accounts:
            print("⚠️  Ҳеҷ аккаунт бо Auto-Reply фаъол нест!")
            print("   Барои фаъол кардан: /auto_reply_on <аккаунт>")
            return
        
        print(f"✅ Аккаунтҳои фаъол: {len(active_accounts)}")
        print()
        print("-"*60)
        print()
        
        # Санҷиш барои ҳар аккаунт
        for i, account in enumerate(active_accounts, 1):
            print(f"[{i}/{len(active_accounts)}] Санҷиши аккаунт: {account.name}")
            print()
            
            try:
                await process_account_auto_reply(account, session)
                print()
                print(f"✅ Аккаунт {account.name} - Муваффақ!")
                
            except Exception as e:
                print()
                print(f"❌ Аккаунт {account.name} - Хатогӣ: {e}")
                import traceback
                traceback.print_exc()
            
            print()
            print("-"*60)
            print()
    
    print()
    print("="*60)
    print("✅ САНҶИШ АНҶОМ!")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(test_auto_reply())
