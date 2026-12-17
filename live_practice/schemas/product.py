# Pydantic v2 schemas (DTOs) for the Product entity
from pydantic import BaseModel, ConfigDict, Field


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Unique product name")
    price: float = Field(..., ge=0, description="Non-negative product price")


class ProductCreate(ProductBase):
    """DTO expected from clients when creating a new product."""
    pass


class ProductUpdate(BaseModel):
    """DTO expected from clients when updating an existing product (supports full or partial fields)."""
    name: str | None = Field(default=None, min_length=1, max_length=255)
    price: float | None = Field(default=None, ge=0)


class ProductResponse(ProductBase):
    """DTO returned by API endpoints, constructible directly from ORM attributes."""
    id: int

    model_config = ConfigDict(from_attributes=True)
