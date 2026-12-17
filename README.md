# FastAPI & SQLAlchemy 2.0 — Modular REST API Implementation Guide

## Objective
Develop a modular REST API using **FastAPI**, **SQLAlchemy 2.0**, and **Pydantic v2** around a `Product` entity, applying a layered architecture, dedicated Entity ↔ DTO mapping, dependency injection with `Depends()`, and centralized exception handling.

> Each bullet describes **what** to build and **why**, while keeping the easy-to-forget identifiers (like `sqlite:///./products.db`, `check_same_thread`, `from_attributes`, `exclude_unset`) tucked naturally in parentheses as quick memory joggers.

---

## Implementation Order & Checklist

Work bottom-up: each file only depends on layers you have already finished.

### Phase 1: Configuration & Database Setup
The foundation: where the database is, how we connect, and how each request gets its own session.

- [ ] **1.1 Settings** (`app/core/config.py`)
  - [ ] Declare a settings class (`BaseSettings`) that reads from the environment / `.env`, so the DB URL is never hard-coded.
  - [ ] Give `DATABASE_URL` a sensible local default (`sqlite:///./products.db`) for development.
  - [ ] Configure `model_config` via `SettingsConfigDict` (`env_file=".env"`, `extra="ignore"`) so unknown `.env` entries don't crash the app.
  - [ ] Expose a single shared `settings` instance that the rest of the app imports.
- [ ] **1.2 Declarative base** (`app/db/base.py`)
  - [ ] Create the `Base` class inheriting from `DeclarativeBase`; it holds the shared metadata used to discover and create tables.
- [ ] **1.3 Engine & session** (`app/db/session.py`)
  - [ ] Build the `engine` (connection pool) from `settings.DATABASE_URL`.
  - [ ] For SQLite, pass `connect_args` with `check_same_thread` disabled since FastAPI may handle a request across worker threads.
  - [ ] Configure `SessionLocal` via `sessionmaker` with `autocommit` and `autoflush` disabled and bound to the engine, so we decide when to flush or commit.
  - [ ] Write the `get_db` generator dependency: open a session → `yield` inside `try` → `rollback` and re-raise on exception → always `close` in `finally`.

---

### Phase 2: Entity Modeling
Describe the `products` table with typed SQLAlchemy 2.0 mappings.

- [ ] **2.1 Product entity** (`app/models/product.py`)
  - [ ] Inherit from `Base` and set `__tablename__` to `"products"`.
  - [ ] Add table-level `__table_args__` (remember the trailing comma so it's a tuple!) with a `CheckConstraint` ensuring `"price >= 0"`.
  - [ ] Use typed `Mapped[...]` annotations and `mapped_column(...)` so Python and SQL types stay in sync:
    - [ ] `id`: integer primary key, indexed and auto-incremented.
    - [ ] `name`: required `String(255)`, unique so two products cannot share a name.
    - [ ] `price`: required `Float`.

---

### Phase 3: DTOs & Mapping
Separate the API contract from the database model and keep conversions in one place.

- [ ] **3.1 DTOs** (`app/schemas/product.py`)
  - [ ] `ProductBase`: shared fields with `Field(...)` constraints (`name` with `min_length=1`, `max_length=255`; `price` with `ge=0`).
  - [ ] `ProductCreate`: inherits from `ProductBase` (no `id` — the database generates it).
  - [ ] `ProductUpdate`: optional fields (`default=None`, keeping the same `Field` constraints) for flexible updates.
  - [ ] `ProductResponse`: adds `id: int` and sets `model_config` with `ConfigDict(from_attributes=True)` so Pydantic reads attributes straight off an ORM object.
- [ ] **3.2 Mapper** (`app/mappers/product_mapper.py`)
  - [ ] Creation DTO → Entity (`to_entity`): build and return a new unsaved `Product` instance.
  - [ ] Update DTO → Entity (`update_entity`): dump only sent fields (`model_dump` with `exclude_unset=True`) and apply non-`None` values onto the entity with `setattr`.
  - [ ] Entity → Response DTO (`to_dto`): convert a `Product` ORM instance using `ProductResponse.model_validate`.
  - [ ] Entities → Response DTOs (`to_dto_list`): convert a list of entities by reusing `to_dto`.

---

### Phase 4: Exceptions & Centralized Handlers
Define business errors first so the Service can raise them cleanly, and translate them to HTTP in one place.

- [ ] **4.1 Business exceptions** (`app/core/exceptions.py`)
  - [ ] Base `AppException(Exception)` storing `message` and forwarding it to `super().__init__`.
  - [ ] `ProductNotFoundException` storing `product_id` with a clear "not found" message.
  - [ ] `ProductAlreadyExistsException` storing `name` with a clear "already exists" message.
- [ ] **4.2 Exception handlers** (`app/core/exception_handlers.py`)
  - [ ] Write `register_exception_handlers(app: FastAPI)` attaching async handlers via `@app.exception_handler(...)` with a consistent `JSONResponse` (`error`, `message`, `request.url.path`):
  - [ ] `ProductNotFoundException` → **404** (`HTTP_404_NOT_FOUND`).
  - [ ] `ProductAlreadyExistsException` → **409** (`HTTP_409_CONFLICT`).
  - [ ] `RequestValidationError` → **422** (`HTTP_422_UNPROCESSABLE_CONTENT`), formatting `exc.errors()` (`loc`, `msg`, `type`).
  - [ ] `SQLAlchemyError` → **500** (`HTTP_500_INTERNAL_SERVER_ERROR`) without leaking raw SQL details.
  - [ ] `Exception` → **500** fallback for any unexpected runtime error.

---

### Phase 5: Layered CRUD (Repository → Service → Router)
Each layer has one job and receives its dependency through `Depends()`.

- [ ] **5.1 Repository** (`app/repositories/product_repository.py`) — database access with entities only
  - [ ] `ProductRepository` receiving `db: Session` in `__init__`.
  - [ ] `create`: `add`, `commit`, and `refresh` (populates generated `id`); `rollback` and re-raise on `SQLAlchemyError`.
  - [ ] `get_all`: run a 2.0 `select(Product)` query via `db.scalars(...).all()`.
  - [ ] `get_by_id`: fetch by primary key via `db.get(Product, product_id)`.
  - [ ] `get_by_name`: run `select(Product).where(...)` via `db.scalars(...).first()` to detect duplicates.
  - [ ] `update`: `commit` and `refresh` the modified entity; `rollback` and re-raise on `SQLAlchemyError`.
  - [ ] `delete`: `db.delete` and `commit`; `rollback` and re-raise on `SQLAlchemyError`.
  - [ ] Dependency provider `get_product_repository` injecting `db: Session = Depends(get_db)`.
- [ ] **5.2 Service** (`app/services/product_service.py`) — business rules, DTOs at the boundary
  - [ ] `ProductService` receiving `repository: ProductRepository` in `__init__`.
  - [ ] `create_product`: if `get_by_name` finds a match, `raise ProductAlreadyExistsException`; else map DTO → entity, save, and map entity → response DTO.
  - [ ] `get_all_products`: fetch all entities and convert via `to_dto_list`.
  - [ ] `get_product_by_id`: fetch by id; `raise ProductNotFoundException` if `None`, else map to response DTO.
  - [ ] `update_product`: ensure product exists (404); if `dto.name` is changing, ensure no other product owns that name (409); apply `update_entity`, save, and return response DTO.
  - [ ] `delete_product`: ensure product exists (404), then delete via repository.
  - [ ] Dependency provider `get_product_service` injecting `Depends(get_product_repository)`.
- [ ] **5.3 Router** (`app/routers/product_router.py`) — HTTP only, logic delegated to the Service
  - [ ] Instantiate `APIRouter` with `prefix="/products"` and `tags=["Products"]`.
  - [ ] `POST "/"` (`HTTP_201_CREATED`, `response_model=ProductResponse`) → create product.
  - [ ] `GET "/"` (`HTTP_200_OK`, `response_model=list[ProductResponse]`) → list all products.
  - [ ] `GET "/{product_id}"` (`HTTP_200_OK`, `response_model=ProductResponse`) → get by path id.
  - [ ] `PUT "/{product_id}"` (`HTTP_200_OK`, `response_model=ProductResponse`) → update by id.
  - [ ] `DELETE "/{product_id}"` (`HTTP_204_NO_CONTENT`) → delete by id.
  - [ ] Inject `service: ProductService = Depends(get_product_service)` in every endpoint.

---

### Phase 6: Application Entry Point
- [ ] **6.1 Wire everything** (`app/main.py`)
  - [ ] Import `app.models.product` so the `Product` table is registered on `Base.metadata` before `create_all` runs.
  - [ ] Define `@asynccontextmanager` `lifespan(app: FastAPI)` calling `Base.metadata.create_all(bind=engine)` before `yield`.
  - [ ] Instantiate `FastAPI` with `title`, `version`, and `lifespan=lifespan`.
  - [ ] Call `register_exception_handlers(app)`.
  - [ ] Mount the product router with `app.include_router(...)`.

---

### Phase 7: Testing, Validation & Deliverables
Run the server, then open Swagger UI at http://127.0.0.1:8000/docs:

```bash
uv run fastapi dev app/main.py
```

- [ ] **7.1 Nominal CRUD**
  - [ ] Create a product → **201** with a generated `id`.
  - [ ] List products → **200** containing it.
  - [ ] Get it by `id` → **200** with the same data.
  - [ ] Update it → **200** with the new values.
  - [ ] Delete it → **204**, and a following get returns **404**.
- [ ] **7.2 Error scenarios**
  - [ ] Unknown `id` on get / update / delete → **404** with your custom JSON shape.
  - [ ] Duplicate `name` on create / update → **409**, and the DB stays consistent.
  - [ ] Invalid body (empty `name`, negative `price`, missing field) → **422** from your `RequestValidationError` handler.
  - [ ] Forced DB / unexpected error → **500** and the transaction is rolled back.
- [ ] **7.3 Architecture review & Deliverables**
  - [ ] Router: no SQLAlchemy queries, no business rules.
  - [ ] Service: no `Session` queries, no `JSONResponse`, only business rules + `raise`.
  - [ ] Repository: only `Product` entities and `Session` operations.
  - [ ] Mapper: owns every Entity ↔ DTO conversion.
  - [ ] Export a Postman collection or screenshots of your Swagger / Postman test runs.
