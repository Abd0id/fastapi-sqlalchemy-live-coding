# SQLAlchemy 2.0 declarative base class for all ORM entities
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Shared declarative base holding table metadata for all ORM entities."""
    pass
