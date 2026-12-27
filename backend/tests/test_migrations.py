from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import CheckConstraint, inspect

from app.models import Base

TABLES = {"users", "subjects", "tasks", "tags", "task_tags", "study_sessions"}


def table_names(connection):
    return set(inspect(connection).get_table_names()) - {"alembic_version"}


def test_migrations_go_down_and_up_again(connection, alembic_config):
    assert table_names(connection) == TABLES

    command.downgrade(alembic_config, "base")
    assert table_names(connection) == set()

    command.upgrade(alembic_config, "head")
    assert table_names(connection) == TABLES


def test_models_match_migrations(connection):
    context = MigrationContext.configure(connection, opts={"compare_server_default": True})

    assert compare_metadata(context, Base.metadata) == []


def test_check_constraints_match_models(connection):
    # compare_metadata may not cover check constraints, so compare their names here.
    inspector = inspect(connection)
    for table in Base.metadata.sorted_tables:
        in_models = {str(c.name) for c in table.constraints if isinstance(c, CheckConstraint)}
        in_database = {c["name"] for c in inspector.get_check_constraints(table.name)}
        assert in_database == in_models, table.name
