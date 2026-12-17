# Service layer: business logic for Product
# Works with DTOs at its boundary, entities inside; raises business exceptions, never HTTP responses
from fastapi import Depends

from live_practice.core.exceptions import (
    ProductAlreadyExistsException,
    ProductNotFoundException,
)
from live_practice.mappers import product_mapper
from live_practice.repositories.product_repository import (
    ProductRepository,
    get_product_repository,
)
from live_practice.schemas.product import (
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
