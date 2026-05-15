from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import health, images, records
from app.core.config import settings


def create_app() -> FastAPI:
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.output_dir.mkdir(parents=True, exist_ok=True)

    application = FastAPI(title=settings.app_name)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(health.router, prefix=settings.api_prefix)
    application.include_router(images.router, prefix=settings.api_prefix)
    application.include_router(records.router, prefix=settings.api_prefix)
    application.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")
    application.mount("/outputs", StaticFiles(directory=settings.output_dir), name="outputs")
    return application


app = create_app()
