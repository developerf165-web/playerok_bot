from aiogram.fsm.state import State, StatesGroup

class AddAccountSG(StatesGroup):
    waiting_for_name = State()   # Интизории номи аккаунт
    waiting_for_email = State()  # Интизории почта
    waiting_for_code = State()   # Интизории коди тасдиқ аз Gmail

class AddProxySG(StatesGroup):
    waiting_for_proxy = State() # Интизории сатри прокси