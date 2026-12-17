# Centralized error handling and FastAPI Exception Handlers
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

# TODO: Bring in ProductNotFoundException and ProductAlreadyExistsException from app.core.exceptions

# TODO: Write register_exception_handlers(app: FastAPI) attaching each async handler via @app.exception_handler(...),
#       returning a consistent JSONResponse (e.g. error, message, and request.url.path):
#       - ProductNotFoundException -> 404 (HTTP_404_NOT_FOUND)
#       - ProductAlreadyExistsException -> 409 (HTTP_409_CONFLICT)
#       - RequestValidationError -> 422 (HTTP_422_UNPROCESSABLE_CONTENT), formatting exc.errors() (loc, msg, type)
#       - SQLAlchemyError -> 500 (HTTP_500_INTERNAL_SERVER_ERROR) without leaking raw SQL details
#       - Exception -> 500 fallback for any unexpected runtime error
