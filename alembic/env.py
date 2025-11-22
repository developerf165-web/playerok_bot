from logging.config import fileConfig
from alembic import context
import sys
import os

# ------------------------------------------------
# Иловаи муҳим: Барои пайдо кардани модулҳои bot/database
# ------------------------------------------------
# Боварӣ ҳосил мекунад, ки Python модулҳои лозимаро меёбад
sys.path.insert(0, os.path.realpath('.')) 
# Инчунин санҷед, ки root directory-и шумо дар C:\Users\Neka\Desktop\кворки\playerok_bot аст.

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import AsyncEngine

# Воридоти engine ва Base
from bot.database.engine import engine, Base

# ------------------------------------------------
# Иловаи КРИТИКӢ: Воридоти ҳамаи моделҳо барои target_metadata
# Ин кафолат медиҳад, ки Alembic ҳамаи ҷадвалҳоро мебинад!
# Ман тахмин мекунам, ки моделҳои шумо дар bot/database/models ҳастанд.
# Агар шумо онҳоро дар файли дигар дошта бошед, лутфан номро иваз кунед.
# ------------------------------------------------
from bot.database.models import User, Proxy, Account, Order 


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    connectable: AsyncEngine = engine

    # Истифодаи run_sync барои кор бо engine-и асинхронӣ
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)


if context.is_offline_mode():
    run_migrations_offline()
else:
    import asyncio
    # Агар ин ҷо хатогӣ диҳад, санҷед, ки Python 3.7+ аст.
    try:
        asyncio.run(run_migrations_online())
    except Exception as e:
        print(f"Error running online migrations: {e}")
        # Ин метавонад ҳангоми иҷро шудани alembic revision дар VSCode рух диҳад