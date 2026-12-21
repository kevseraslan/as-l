from logging.config import fileConfig

from alembic import context

config = context.config
if config.config_file_name:
    fileConfig(config.config_file_name)

# Import the Flask app so its complete SQLAlchemy metadata is registered.
from app import app, db  # noqa: E402

target_metadata = db.metadata


def run_migrations_offline():
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    connectable = db.engine
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()


with app.app_context():
    # Flask-SQLAlchemy resolves db.engine and db.metadata through current_app.
    # Keep both the autogenerate and upgrade paths inside this context.
    target_metadata = db.metadata
    if context.is_offline_mode():
        run_migrations_offline()
    else:
        run_migrations_online()
