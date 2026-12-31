from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables and .env."""

    APP_NAME: str = "LocalFix"
    APP_ENV: str = "development"
    DEBUG: bool = True

    SECRET_KEY: str = "localfix-dev-secret-change-in-production-min-32-chars"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_NAME: str = "localfix_db"
    DB_MODE: str = "auto"  # auto | mysql | sqlite
    DATABASE_URL: str | None = None

    CORS_ORIGINS: str = "http://127.0.0.1:8000,http://localhost:8000"

    UPLOAD_DIR: str = "backend/uploads"
    MAX_UPLOAD_SIZE_MB: int = 5

    LLM_PROVIDER: str = "gemini"
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "gemini-2.5-flash"
    LLM_BASE_URL: str = "https://api.openai.com/v1"

    PAYMENT_TEST_MODE: bool = True
    PAYMENT_CURRENCY: str = "INR"

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def sqlalchemy_database_uri(self) -> str:
        """Build the SQLAlchemy MySQL connection URI."""
        if self.DATABASE_URL:
            return self.DATABASE_URL
        user = quote_plus(self.DB_USER)
        password = quote_plus(self.DB_PASSWORD)
        return (
            f"mysql+pymysql://{user}:{password}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
        )

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse comma-separated CORS origins."""
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def upload_path(self) -> Path:
        """Return absolute path to the uploads directory."""
        p = Path(self.UPLOAD_DIR)
        return p if p.is_absolute() else PROJECT_ROOT / p

    @property
    def frontend_path(self) -> Path:
        """Return absolute path to the frontend directory."""
        return PROJECT_ROOT / "frontend"


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
