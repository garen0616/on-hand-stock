from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routers import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Placeholder for DB pools or workers.
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="On-Hand Stock Analyzer API", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(api_router)
    return app


app = create_app()
