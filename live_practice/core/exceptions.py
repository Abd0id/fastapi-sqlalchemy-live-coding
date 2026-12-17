# Custom exceptions for business (domain) errors
# They carry no HTTP knowledge: the Service raises them, the handlers translate them


class AppException(Exception):
    """Base exception for all domain/business errors in the application."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class ProductNotFoundException(AppException):
    """Raised when a requested product ID does not exist in the database."""

    def __init__(self, product_id: int) -> None:
        self.product_id = product_id
        super().__init__(f"Product with id={product_id} was not found.")


class ProductAlreadyExistsException(AppException):
    """Raised when creating or updating a product with a name that is already taken."""

    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"A product named '{name}' already exists.")
