from collections.abc import Generator
import pymysql
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from backend.app.core.config import PROJECT_ROOT, get_settings


def _try_ensure_mysql_db() -> bool:
    """Ensure localfix_db exists on MySQL. Return True if MySQL is reachable."""
    settings = get_settings()
    if settings.DB_PASSWORD == "your_mysql_password":
        return False
    try:
        conn = pymysql.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            charset="utf8mb4",
            connect_timeout=3,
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
        return True
    except Exception:
        return False


def _resolve_database_uri() -> str:
    """Resolve effective database URI with safe SQLite fallback in auto mode."""
    settings = get_settings()
    if settings.DATABASE_URL:
        return settings.DATABASE_URL

    mode = settings.DB_MODE.lower().strip()
    sqlite_uri = f"sqlite:///{(PROJECT_ROOT / 'localfix.db').as_posix()}"

    if mode == "sqlite":
        return sqlite_uri

    if mode == "auto":
        if _try_ensure_mysql_db():
            return settings.sqlalchemy_database_uri
        print(
            "[LocalFix] MySQL not configured/reachable yet — using local SQLite (localfix.db). "
            "Set DB_PASSWORD in .env anytime to switch to MySQL."
        )
        return sqlite_uri

    # Strict mysql mode
    _try_ensure_mysql_db()
    return settings.sqlalchemy_database_uri


def _build_engine():
    uri = _resolve_database_uri()
    connect_args = {}
    kwargs = {"pool_pre_ping": True}
    if uri.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    else:
        kwargs["pool_recycle"] = 1800
        kwargs["pool_size"] = 10
        kwargs["max_overflow"] = 20
    return create_engine(uri, connect_args=connect_args, **kwargs)


engine = _build_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def ensure_database_initialized() -> None:
    """Create all 15 tables and seed starter data idempotently."""
    from backend.app.db.base import Base
    from backend.app.db.seed import seed_initial_data
    import backend.app.models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()


def get_db() -> Generator[Session, None, None]:
    """Yield a transactional SQLAlchemy session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
