from sqlalchemy import BigInteger, String, ForeignKey, Text, Boolean, DateTime, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from bot.database.engine import Base

# ----------------------------
# 1. Ҷадвали истифодабарандагони бот
# ----------------------------
class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    username: Mapped[str] = mapped_column(String, nullable=True)
    reg_date: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())


# ----------------------------
# 2. Ҷадвали Проксиҳо
# ----------------------------
class Proxy(Base):
    __tablename__ = 'proxies'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ip_port: Mapped[str] = mapped_column(String, unique=True)       # мисол: 192.168.1.1:8000
    auth: Mapped[str] = mapped_column(String, nullable=True)        # мисол: user:pass
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Робита бо аккаунтҳо
    accounts = relationship("Account", back_populates="proxy")


# ----------------------------
# 3. Ҷадвали Аккаунтҳои сайт
# ----------------------------
class Account(Base):
    __tablename__ = 'accounts'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger)
    name: Mapped[str] = mapped_column(String)
    cookie_data: Mapped[str] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_check: Mapped[DateTime] = mapped_column(DateTime(timezone=True), nullable=True)

    # Танзимоти нав
    auto_reply_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    welcome_text: Mapped[str] = mapped_column(Text, nullable=True)

    proxy_id: Mapped[int] = mapped_column(ForeignKey('proxies.id'), nullable=True)
    proxy = relationship("Proxy", back_populates="accounts")

    # Робита бо заказҳо
    orders = relationship("Order", back_populates="account")
    
    # 🔥 UNIQUE: Як Telegram + Як Логин = Фақат 1 маротиба!
    __table_args__ = (
        UniqueConstraint('user_id', 'name', name='unique_user_account'),
    )


# ----------------------------
# 4. Ҷадвали Заказҳо
# ----------------------------
class Order(Base):
    __tablename__ = 'orders'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id_site: Mapped[str] = mapped_column(String, unique=True)  # ID заказ дар сайт (#12345)
    title: Mapped[str] = mapped_column(String)                       # Номи мол
    price: Mapped[str] = mapped_column(String)                       # Нарх
    buyer_name: Mapped[str] = mapped_column(String)                  # Харидор
    status: Mapped[str] = mapped_column(String, default="new")       # new, delivered, completed
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    account_id: Mapped[int] = mapped_column(ForeignKey('accounts.id'))
    account = relationship("Account", back_populates="orders")


class AutoItem(Base):
    __tablename__ = 'auto_items'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    # Калимаи калидӣ. Агар дар номи заказ ин калима бошад, бот мефаҳмад.
    trigger_word: Mapped[str] = mapped_column(String, unique=True) 
    # Номи мол барои шумо (масалан "Brawl Stars 80 Gems")
    name: Mapped[str] = mapped_column(String)

    keys = relationship("AutoKey", back_populates="item")


class AutoKey(Base):
    __tablename__ = 'auto_keys'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    item_id: Mapped[int] = mapped_column(ForeignKey('auto_items.id'))
    
    data: Mapped[str] = mapped_column(Text) # Логин:парол ё код
    is_used: Mapped[bool] = mapped_column(Boolean, default=False) # Истифода шудааст ё не

    item = relationship("AutoItem", back_populates="keys")