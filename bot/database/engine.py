# bot/database/engine.py

import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

# ---------------------------
#  DATABASE ENGINE
# ---------------------------
from config.settings import DB_URL

engine = create_async_engine(
    DB_URL,
    echo=False,
    future=True
)

session_maker = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)
