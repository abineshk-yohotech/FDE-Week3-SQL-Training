import os
import sys
import logging

from pathlib import Path
from logging.config import fileConfig

from dotenv import load_dotenv
from sqlalchemy import create_engine, pool
from sqlalchemy.engine import make_url
from alembic import context

project_dir = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_dir))

from models import Base

load_dotenv(project_dir / ".env", override=True)

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

database_url = make_url(os.environ["DATABASE_URL"])

# Prevent migrations against previous training databases
if database_url.database != "fde_week3_migrations":
    raise RuntimeError("Incorrect migration database")

target_metadata = Base.metadata

# Save actual migration execution logs
reports = project_dir.parents[2] / "reports" / "Day_3"
reports.mkdir(parents=True, exist_ok=True)

handler = logging.FileHandler(
    reports / "11_migration_execution.txt",
    encoding="utf-8"
)

handler.setFormatter(
    logging.Formatter("%(levelname)s: %(message)s")
)

logging.getLogger("alembic").addHandler(handler)


def run_migrations_offline():
    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        literal_binds=True
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    engine = create_engine(
        database_url,
        poolclass=pool.NullPool
    )

    with engine.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

    engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()