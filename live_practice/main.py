# Entry point of the FastAPI practice application
from contextlib import asynccontextmanager

from fastapi import FastAPI

import live_practice.models.product  # noqa: F401 — registers Product table on Base.metadata
from live_practice.core.exception_handlers import register_exception_handlers
from live_practice.db.base import Base
from live_practice.db.session import engine
from live_practice.routers.product_router import router as product_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create any missing database tables on startup
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Products REST API (Practice Reference)",
    description="Modular FastAPI + SQLAlchemy 2.0 + Pydantic v2 CRUD API",
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)
app.include_router(product_router)
