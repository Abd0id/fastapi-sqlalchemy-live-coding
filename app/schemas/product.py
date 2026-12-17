# Pydantic v2 schemas (DTOs) for the Product entity
from pydantic import BaseModel, ConfigDict, Field

# TODO: Create ProductBase with shared fields and Field(...) constraints
#       (name: min_length=1, max_length=255; price: ge=0 so negative prices are rejected at validation)
# TODO: Create ProductCreate inheriting from ProductBase (no id — the database generates it)
# TODO: Create ProductUpdate with optional fields (default=None, keeping the same Field constraints) for flexible updates
# TODO: Create ProductResponse adding id: int, and configure model_config with ConfigDict(from_attributes=True)
#       so Pydantic can read attributes directly off a SQLAlchemy ORM object
