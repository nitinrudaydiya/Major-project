import sys
from pathlib import Path

# Ensure project root is importable when executed directly
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pymysql
from backend.app.core.config import get_settings
from backend.app.db.base import Base
from backend.app.db.session import SessionLocal, engine
from backend.app.db.seed import seed_initial_data
import backend.app.models  # noqa: F401 - register all 15 ORM models


def ensure_mysql_database() -> None:
    """Create the MySQL database if it does not already exist."""
    settings = get_settings()
    if settings.DATABASE_URL and settings.DATABASE_URL.startswith("sqlite"):
        return

    conn = pymysql.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        charset="utf8mb4",
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{settings.DB_NAME}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create database, initialize all 15 tables, and seed initial records."""
    ensure_mysql_database()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        summary = seed_initial_data(db)
        print("LocalFix database initialized successfully:", summary)
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
