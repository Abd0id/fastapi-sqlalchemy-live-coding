# Mapping operations between the SQLAlchemy Product entity and the Pydantic DTOs
# Keeps conversions in one place so neither the Service nor the Router builds objects by hand

# TODO: Bring in the Product entity and the ProductCreate, ProductUpdate, ProductResponse DTOs

# TODO: DTO -> Entity (create): build and return a new unsaved Product instance from ProductCreate fields
# TODO: DTO -> Entity (update): dump only sent fields from ProductUpdate (model_dump with exclude_unset=True)
#       and apply non-None values onto the existing entity with setattr
# TODO: Entity -> DTO (single): convert a Product ORM entity into ProductResponse (using model_validate)
# TODO: Entities -> DTOs (list): convert a list of Product entities by reusing the single-item mapper
