# FastAPI & SQLAlchemy 2.0 — Complete Code Reference (`app/`)

All 12 files you need to write during the live coding session, ordered bottom-up so every file you write already has its imports ready.

---

## Phase 1: Configuration & Database Setup

### 1. `app/core/config.py`
```python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./products.db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
```

### 2. `app/db/base.py`
```python
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
```

### 3. `app/db/session.py`
```python
from collections.abc import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

connect_args = (
    {"check_same_thread": False}
    if settings.DATABASE_URL.startswith("sqlite")
    else {}
)

engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
```

---

## Phase 2: Entity Modeling

### 4. `app/models/product.py`
```python
from sqlalchemy import CheckConstraint, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Product(Base):
    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("price >= 0", name="check_product_price_non_negative"),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True, index=True, autoincrement=True
    )
    name: Mapped[str] = mapped_column(
        String(255), nullable=False, unique=True
    )
    price: Mapped[float] = mapped_column(Float, nullable=False)
```

---

## Phase 3: DTOs & Entity-DTO Mapping

### 5. `app/schemas/product.py`
```python
from pydantic import BaseModel, ConfigDict, Field


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    price: float = Field(..., ge=0)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    price: float | None = Field(default=None, ge=0)


class ProductResponse(ProductBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
```

### 6. `app/mappers/product_mapper.py`
```python
from app.models.product import Product
from app.schemas.product import (
    ProductCreate,
    ProductResponse,
    ProductUpdate,
)


def to_entity(dto: ProductCreate) -> Product:
    return Product(name=dto.name, price=dto.price)


def update_entity(entity: Product, dto: ProductUpdate) -> Product:
    update_data = dto.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            setattr(entity, field, value)
    return entity


def to_dto(entity: Product) -> ProductResponse:
    return ProductResponse.model_validate(entity)


def to_dto_list(entities: list[Product]) -> list[ProductResponse]:
    return [to_dto(entity) for entity in entities]
```

---

## Phase 4: Custom Exceptions & Centralized Exception Handlers

### 7. `app/core/exceptions.py`
```python
class AppException(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class ProductNotFoundException(AppException):
    def __init__(self, product_id: int) -> None:
        self.product_id = product_id
        super().__init__(f"Product with id={product_id} was not found.")


class ProductAlreadyExistsException(AppException):
    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"A product named '{name}' already exists.")
```

### 8. `app/core/exception_handlers.py`
```python
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.core.exceptions import (
    ProductAlreadyExistsException,
    ProductNotFoundException,
)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ProductNotFoundException)
    async def product_not_found_handler(
        request: Request, exc: ProductNotFoundException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "error": "Not Found",
                "message": exc.message,
                "path": str(request.url.path),
            },
        )

    @app.exception_handler(ProductAlreadyExistsException)
    async def product_conflict_handler(
        request: Request, exc: ProductAlreadyExistsException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "error": "Conflict",
                "message": exc.message,
                "path": str(request.url.path),
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        details = [
            {
                "field": ".".join(str(loc) for loc in err["loc"]),
                "message": err["msg"],
                "type": err["type"],
            }
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={
                "error": "Validation Error",
                "message": "Invalid request payload or parameters.",
                "details": details,
                "path": str(request.url.path),
            },
        )

    @app.exception_handler(SQLAlchemyError)
    async def database_exception_handler(
        request: Request, exc: SQLAlchemyError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Database Error",
                "message": "An unexpected database error occurred.",
                "path": str(request.url.path),
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Internal Server Error",
                "message": "An unexpected internal error occurred.",
                "path": str(request.url.path),
            },
        )
```

---

## Phase 5: Layered CRUD (Repository → Service → Router)

### 9. `app/repositories/product_repository.py`
```python
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.product import Product


class ProductRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, product: Product) -> Product:
        try:
            self.db.add(product)
            self.db.commit()
            self.db.refresh(product)
            return product
        except SQLAlchemyError:
            self.db.rollback()
            raise

    def get_all(self) -> list[Product]:
        stmt = select(Product).order_by(Product.id)
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, product_id: int) -> Product | None:
        return self.db.get(Product, product_id)

    def get_by_name(self, name: str) -> Product | None:
        stmt = select(Product).where(Product.name == name)
        return self.db.scalars(stmt).first()

    def update(self, product: Product) -> Product:
        try:
            self.db.commit()
            self.db.refresh(product)
            return product
        except SQLAlchemyError:
            self.db.rollback()
            raise

    def delete(self, product: Product) -> None:
        try:
            self.db.delete(product)
            self.db.commit()
        except SQLAlchemyError:
            self.db.rollback()
            raise


def get_product_repository(db: Session = Depends(get_db)) -> ProductRepository:
    return ProductRepository(db)
```

### 10. `app/services/product_service.py`
```python
from fastapi import Depends

from app.core.exceptions import (
    ProductAlreadyExistsException,
    ProductNotFoundException,
)
from app.mappers import product_mapper
from app.repositories.product_repository import (
    ProductRepository,
    get_product_repository,
)
from app.schemas.product import (
    ProductCreate,
    ProductResponse,
    ProductUpdate,
)


class ProductService:
    def __init__(self, repository: ProductRepository) -> None:
        self.repository = repository

    def create_product(self, dto: ProductCreate) -> ProductResponse:
        if self.repository.get_by_name(dto.name) is not None:
            raise ProductAlreadyExistsException(dto.name)

        entity = product_mapper.to_entity(dto)
        saved_entity = self.repository.create(entity)
        return product_mapper.to_dto(saved_entity)

    def get_all_products(self) -> list[ProductResponse]:
        entities = self.repository.get_all()
        return product_mapper.to_dto_list(entities)

    def get_product_by_id(self, product_id: int) -> ProductResponse:
        entity = self.repository.get_by_id(product_id)
        if entity is None:
            raise ProductNotFoundException(product_id)
        return product_mapper.to_dto(entity)

    def update_product(self, product_id: int, dto: ProductUpdate) -> ProductResponse:
        entity = self.repository.get_by_id(product_id)
        if entity is None:
            raise ProductNotFoundException(product_id)

        if dto.name is not None and dto.name != entity.name:
            existing = self.repository.get_by_name(dto.name)
            if existing is not None and existing.id != product_id:
                raise ProductAlreadyExistsException(dto.name)

        product_mapper.update_entity(entity, dto)
        updated_entity = self.repository.update(entity)
        return product_mapper.to_dto(updated_entity)

    def delete_product(self, product_id: int) -> None:
        entity = self.repository.get_by_id(product_id)
        if entity is None:
            raise ProductNotFoundException(product_id)
        self.repository.delete(entity)


def get_product_service(
    repository: ProductRepository = Depends(get_product_repository),
) -> ProductService:
    return ProductService(repository)
```

### 11. `app/routers/product_router.py`
```python
from fastapi import APIRouter, Depends, status

from app.schemas.product import (
    ProductCreate,
    ProductResponse,
    ProductUpdate,
)
from app.services.product_service import (
    ProductService,
    get_product_service,
)

router = APIRouter(prefix="/products", tags=["Products"])


@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_product(
    dto: ProductCreate,
    service: ProductService = Depends(get_product_service),
) -> ProductResponse:
    return service.create_product(dto)


@router.get(
    "/",
    response_model=list[ProductResponse],
    status_code=status.HTTP_200_OK,
)
def get_all_products(
    service: ProductService = Depends(get_product_service),
) -> list[ProductResponse]:
    return service.get_all_products()


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
)
def get_product_by_id(
    product_id: int,
    service: ProductService = Depends(get_product_service),
) -> ProductResponse:
    return service.get_product_by_id(product_id)


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
)
def update_product(
    product_id: int,
    dto: ProductUpdate,
    service: ProductService = Depends(get_product_service),
) -> ProductResponse:
    return service.update_product(product_id, dto)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
) -> None:
    service.delete_product(product_id)
```

---

## Phase 6: Application Entry Point

### 12. `app/main.py`
```python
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
```

---

## Run & Test
```bash
uv run fastapi dev app/main.py
```
Swagger UI: `http://127.0.0.1:8000/docs`
