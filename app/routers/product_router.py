# Router layer: REST endpoints for the Product resource
# Only HTTP concerns: paths, status codes, request/response models; all logic is delegated to the Service
from fastapi import APIRouter, Depends, status

# TODO: Bring in ProductCreate, ProductUpdate, ProductResponse and ProductService + get_product_service

# TODO: Instantiate APIRouter with prefix="/products" and tags=["Products"]
# TODO: POST "/" (HTTP_201_CREATED, response_model=ProductResponse) -> create a product
# TODO: GET "/" (HTTP_200_OK, response_model=list[ProductResponse]) -> list all products
# TODO: GET "/{product_id}" (HTTP_200_OK, response_model=ProductResponse) -> get one product by path id
# TODO: PUT "/{product_id}" (HTTP_200_OK, response_model=ProductResponse) -> update product by id
# TODO: DELETE "/{product_id}" (HTTP_204_NO_CONTENT) -> delete product by id (returns None)
# TODO: Inject service: ProductService = Depends(get_product_service) in every endpoint
