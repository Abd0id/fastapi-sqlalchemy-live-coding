# Mapping operations between the SQLAlchemy Product entity and the Pydantic DTOs
# Keeps conversions in one place so neither the Service nor the Router builds objects by hand
from live_practice.models.product import Product
from live_practice.schemas.product import (
    ProductCreate,
    ProductResponse,
    ProductUpdate,
)


def to_entity(dto: ProductCreate) -> Product:
    """Convert a creation DTO into a brand-new (unsaved) Product entity."""
    return Product(name=dto.name, price=dto.price)


def update_entity(entity: Product, dto: ProductUpdate) -> Product:
    """Apply only the provided fields from an update DTO onto an existing Product entity."""
    update_data = dto.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            setattr(entity, field, value)
    return entity


def to_dto(entity: Product) -> ProductResponse:
    """Convert a Product ORM entity into a ProductResponse DTO."""
    return ProductResponse.model_validate(entity)


def to_dto_list(entities: list[Product]) -> list[ProductResponse]:
    """Convert a list of Product ORM entities into a list of ProductResponse DTOs."""
    return [to_dto(entity) for entity in entities]
