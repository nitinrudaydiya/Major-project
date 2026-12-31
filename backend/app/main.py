from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.app.api.routes import (
    admin,
    auth,
    categories,
    chatbot,
    customer,
    payments,
    provider,
    services,
)
from backend.app.core.config import get_settings
from backend.app.core.exceptions import register_exception_handlers
from backend.app.db.session import ensure_database_initialized


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Ensure tables and starter catalog exist automatically on startup."""
    ensure_database_initialized()
    yield


def create_app() -> FastAPI:
    """Create and configure the LocalFix FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=f"{settings.APP_NAME} API",
        version="1.0.0",
        description="Full-stack home services booking marketplace backend",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    # API v1 routes
    api_prefix = "/api/v1"
    app.include_router(auth.router, prefix=api_prefix)
    app.include_router(categories.router, prefix=api_prefix)
    app.include_router(services.router, prefix=api_prefix)
    app.include_router(customer.router, prefix=api_prefix)
    app.include_router(payments.router, prefix=api_prefix)
    app.include_router(provider.router, prefix=api_prefix)
    app.include_router(admin.router, prefix=api_prefix)
    app.include_router(chatbot.router, prefix=api_prefix)

    @app.get("/health", tags=["Health"])
    def health_check():
        return {"status": "ok", "app": settings.APP_NAME}

    # Ensure upload subfolders exist and mount static files
    for sub in ("avatars", "documents", "services"):
        (settings.upload_path / sub).mkdir(parents=True, exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=str(settings.upload_path)), name="uploads")

    if settings.frontend_path.exists():
        app.mount(
            "/",
            StaticFiles(directory=str(settings.frontend_path), html=True),
            name="frontend",
        )

    return app


app = create_app()
