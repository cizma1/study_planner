from logging.config import fileConfig

from alembic import context
from sqlalchemy import Connection

from app.database import engine
from app.models import Base


def run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=Base.metadata, compare_server_default=True)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    raise SystemExit("Offline mode is not supported. Run the migration against a database.")

# The tests pass their own connection, so migrations never reach the development database.
test_connection = context.config.attributes.get("connection")
if test_connection is not None:
    run_migrations(test_connection)
else:
    fileConfig(context.config.config_file_name)
    with engine.connect() as connection:
        run_migrations(connection)
