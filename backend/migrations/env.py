from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.cors.config import settings
from app.models.models import Base   # adjust to your actual import path

config = context.config

# Same database as the API: DATABASE_URL from the environment or backend/.env (production sets it in docker compose).
# "%" must be doubled because alembic passes the value through ConfigParser.
config.set_main_option("sqlalchemy.url", settings.database_url.replace("%", "%%"))

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def include_object(obj, name, type_, reflected, compare_to):
    # Never touch Directus tables
    if type_ == "table" and (
        name.startswith("directus_") or obj.info.get("managed_by") == "directus"
    ):
        return False
    # Partial indexes of migration l3b8d4e1a7c2 (rows that have a schedule date): not declared in the models on purpose
    if type_ == "index" and reflected and name and name.endswith(("_publish_at", "_expire_at")):
        return False
    return True


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_object=include_object,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_object=include_object,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()