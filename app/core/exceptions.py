# Custom exceptions for business (domain) errors
# They carry no HTTP knowledge: the Service raises them, the handlers translate them

# TODO: Create a base AppException(Exception) storing a message attribute and forwarding it to super().__init__
# TODO: Create ProductNotFoundException storing product_id and building a clear "not found" message
# TODO: Create ProductAlreadyExistsException storing name and building a clear "already exists" message
