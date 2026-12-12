from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session, sessionmaker

from app.api.error_handlers import register_error_handlers
from app.api.v1.router import api_router
from app.core.config import Settings, get_settings
from app.core.cors import cors_origins_for
from app.db.session import build_engine, build_session_factory
from app.services.contact_notifier import ContactNotifier, build_contact_notifier


def create_app(
    settings: Settings | None = None,
    session_factory: sessionmaker[Session] | None = None,
    contact_notifier: ContactNotifier | None = None,
) -> FastAPI:
    settings = settings or get_settings()
    docs_enabled = settings.environment != "production"
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        docs_url="/docs" if docs_enabled else None,
        redoc_url="/redoc" if docs_enabled else None,
        openapi_url="/openapi.json" if docs_enabled else None,
    )

    app.state.settings = settings
    app.state.session_factory = session_factory or build_session_factory(build_engine(settings))
    app.state.contact_notifier = contact_notifier or build_contact_notifier(settings)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins_for(settings.environment),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_error_handlers(app)

    @app.middleware("http")
    async def block_search_engines(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive, nosnippet"
        return response

    @app.get("/robots.txt", include_in_schema=False, response_class=PlainTextResponse)
    def robots() -> str:
        return "User-agent: *\nDisallow: /\n"

    @app.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok", "environment": settings.environment}

    media_dir = Path(__file__).resolve().parent.parent / "media"
    media_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/media", StaticFiles(directory=media_dir), name="media")
    app.include_router(api_router, prefix=settings.api_prefix)
    return app


app = create_app()

