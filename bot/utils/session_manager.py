# Ин ҷо мо браузерҳои кушодаро муваққатан нигоҳ медорем
# Format: { user_id: { "browser": browser_obj, "context": context_obj, "page": page_obj, "playwright": p_obj } }
active_browsers = {}

async def close_session(user_id: int):
    """Махкам кардани браузери корбар агар кушода бошад"""
    if user_id in active_browsers:
        data = active_browsers[user_id]
        try:
            await data['browser'].close()
            await data['playwright'].stop()
        except:
            pass
        del active_browsers[user_id]