"""Database configuration and session management."""
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel, Session

from app.config import settings

# Create synchronous engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.ENVIRONMENT == "development",
)

# Create synchronous session factory
session_maker = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=Session,
)


def init_db() -> None:
    """Initialize database tables.

    This should be called on application startup.
    Creates all tables defined in SQLModel metadata.
    Also adds missing columns for schema evolution.
    """
    SQLModel.metadata.create_all(engine)
    _migrate_columns()


def get_db() -> Generator[Session, None, None]:
    """Dependency that provides database session.

    Yields:
        Session: Database session that automatically closes after use

    Example:
        @app.get("/items")
        async def get_items(db: Session = Depends(get_db)):
            # Use db session here
            pass
    """
    with session_maker() as session:
        yield session


def _migrate_columns() -> None:
    """Add missing columns to existing tables (lightweight dev migration)."""
    import logging
    from sqlalchemy import text, inspect

    logger = logging.getLogger(__name__)

    inspector = inspect(engine)

    def _add_column_if_missing(table: str, column: str, col_type: str, default: str = ""):
        """Add a column to a table if it doesn't exist."""
        existing = [c["name"] for c in inspector.get_columns(table)]
        if column not in existing:
            default_clause = f" DEFAULT {default}" if default else ""
            stmt = text(f'ALTER TABLE {table} ADD COLUMN {column} {col_type}{default_clause}')
            with engine.begin() as conn:
                conn.execute(stmt)
            logger.info(f"Added column {table}.{column}")

    try:
        tables = inspector.get_table_names()

        # Tasks table migrations
        if "tasks" in tables:
            _add_column_if_missing("tasks", "priority", "VARCHAR(10)", "'medium'")
            _add_column_if_missing("tasks", "due_date", "TIMESTAMP", "NULL")
            _add_column_if_missing("tasks", "category_id", "INTEGER", "NULL")
            _add_column_if_missing("tasks", "display_order", "INTEGER", "0")

        # Users table migrations
        if "users" in tables:
            _add_column_if_missing("users", "email_verified", "BOOLEAN", "FALSE")
            _add_column_if_missing("users", "email_verify_token", "VARCHAR(255)", "NULL")
            _add_column_if_missing("users", "email_verify_expires", "TIMESTAMP", "NULL")
            _add_column_if_missing("users", "password_reset_token", "VARCHAR(255)", "NULL")
            _add_column_if_missing("users", "password_reset_expires", "TIMESTAMP", "NULL")
            _add_column_if_missing("users", "refresh_token_hash", "VARCHAR(255)", "NULL")

    except Exception as e:
        logger.warning(f"Column migration skipped or failed: {e}")


# Alias for backward compatibility
get_session = get_db
