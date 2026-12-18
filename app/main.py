# Entry point of the FastAPI application
from contextlib import asynccontextmanager
from fastapi import FastAPI

# TODO: Bring in Base (app.db.base), engine (app.db.session), register_exception_handlers, and the product router
# TODO: Import app.models.product so the Product table is registered on Base.metadata before create_all runs

# TODO: Define an @asynccontextmanager async lifespan(app: FastAPI) that runs Base.metadata.create_all(bind=engine) before yield
# TODO: Instantiate FastAPI with title, version, and lifespan=lifespan
# TODO: Call register_exception_handlers(app) to wire centralized error handling
# TODO: Mount the product router with app.include_router(...)
from contextlib import asynccontextmanager

from fastapi import FastAPI

import app.models.product  # noqa: F401
from app.core.exception_handlers import register_exception_handlers
from app.db.base import Base
from app.db.session import engine
from app.routers.product_router import router as product_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Products REST API",
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)
app.include_router(product_router)