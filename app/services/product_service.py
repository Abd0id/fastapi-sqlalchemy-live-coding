# Service layer: business logic for Product
# Works with DTOs at its boundary, entities inside; raises business exceptions, never HTTP responses
from fastapi import Depends

# TODO: Bring in ProductRepository + get_product_repository, the DTOs, product_mapper, and the custom exceptions

# TODO: Create ProductService receiving repository: ProductRepository in __init__
# TODO: create_product: if repository.get_by_name finds a match, raise ProductAlreadyExistsException;
#       otherwise map DTO -> entity, save via repository, and map entity -> response DTO
# TODO: get_all_products: fetch all entities and convert with the list mapper
# TODO: get_product_by_id: fetch by id; raise ProductNotFoundException if None, else map to response DTO
# TODO: update_product: ensure product exists (else raise not-found); if dto.name is changing, ensure no other
#       product owns that name (else raise conflict); apply update mapper, save, and return response DTO
# TODO: delete_product: ensure product exists (else raise not-found), then delete via repository
# TODO: Write get_product_service provider injecting repository via Depends(get_product_repository)
