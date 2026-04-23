from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from db.base import Base
from db.session import engine
from routes.groups import router as groups_router
from routes.rooms import router as rooms_router
from routes.schedule import router as schedule_router
from routes.teachers import router as teachers_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="AI Schedule Generator API",
        version="1.0.0",
        lifespan=lifespan,
    )

    cors_kwargs = {
        "allow_credentials": True,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }

    if settings.app_env.lower() == "production":
        app.add_middleware(
            CORSMiddleware,
            allow_origins=[settings.frontend_url],
            **cors_kwargs,
        )
    else:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=[
                "http://localhost:5173",
                "https://frontend-domain.infinityfreeapp.com",
            ],
            allow_origin_regex="https?://.*",
            **cors_kwargs,
        )

    @app.get("/health")
    def healthcheck():
        return {"status": "ok", "environment": settings.app_env}

    app.include_router(teachers_router, prefix="/teachers", tags=["teachers"])
    app.include_router(groups_router, prefix="/groups", tags=["groups"])
    app.include_router(rooms_router, prefix="/rooms", tags=["rooms"])
    app.include_router(schedule_router, prefix="/schedule", tags=["schedule"])
    return app

