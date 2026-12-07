"""Application factory. Run with:  uvicorn app.main:create_app --factory --no-access-log"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ml.inference import load_model_service

from .api.router import api_router
from .core.config import Settings
from .core.error_handlers import register_error_handlers
from .core.rate_limit import LoginLimiter
from .core.storage import Storage
from .db.mongo import connect
from .middleware.request_log import add_request_log
from .middleware.security_headers import add_security_headers
from .middleware.upload_limit import add_upload_limit
from .web import mount_website

log = logging.getLogger("chestvision")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        client, app.state.db = connect(settings.mongodb_uri, settings.mongodb_db)
        app.state.storage = Storage(settings.storage_path)
        app.state.model = load_model_service(settings.model_path)  # loaded exactly once
        log.info("Model status: %s", app.state.model.status_message)
        yield
        client.close()

    app = FastAPI(title=settings.app_name, lifespan=lifespan)
    app.state.settings = settings
    app.state.login_limiter = LoginLimiter()
    register_error_handlers(app)
    add_upload_limit(app, settings.max_upload_bytes, settings.max_upload_mb)
    add_security_headers(app)
    add_request_log(app)
    app.add_middleware(  # added last so it wraps everything, including early rejections
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
        expose_headers=["Content-Disposition"],
    )
    app.include_router(api_router)
    if settings.web_dir:
        mount_website(app, settings.resolve(settings.web_dir))
    return app
