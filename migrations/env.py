import os
import sys
from pathlib import Path
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
from dotenv import load_dotenv

# The application modules live under src/, while Alembic is configured from
# the repository root. Add src/ so the migration environment can import models.
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root / "src"))

from db_context import Base
from models.account import Account
from models.comment_files import CommentFile
from models.comments import Comment
from models.followers import Follower
from models.followings import Following
from models.trips import Trip
from models.trip_files import TripFile
from models.user_commet_interaction import UserCommentInteraction
from models.user_trips_interaction import UserTripInteraction
from models.user_trip_file_interaction import UserTripFileInteraction

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Load the project .env and provide its connection string to Alembic.
load_dotenv(project_root / ".env")
connection_string = os.getenv("CONNECTION_STRING")
if not connection_string:
    raise RuntimeError("CONNECTION_STRING environment variable is not set")
if connection_string.startswith("postgres://"):
    connection_string = connection_string.replace("postgres://", "postgresql+psycopg://", 1)
elif connection_string.startswith("postgresql://"):
    connection_string = connection_string.replace("postgresql://", "postgresql+psycopg://", 1)
elif connection_string.startswith("postgresql+psycopg2://"):
    connection_string = connection_string.replace("postgresql+psycopg2://", "postgresql+psycopg://", 1)
config.set_main_option("sqlalchemy.url", connection_string.replace("%", "%%"))

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
