# Product entity defined with modern SQLAlchemy 2.0 syntax
from sqlalchemy import CheckConstraint, Float, String
from sqlalchemy.orm import Mapped, mapped_column

# TODO: Bring in Base from app.db.base
# TODO: Create the Product entity inheriting from Base and set __tablename__ to "products"
# TODO: Add table-level __table_args__ (must be a tuple!) with a CheckConstraint ensuring "price >= 0"
# TODO: Use Mapped[...] and mapped_column(...) for all columns so Python types and SQL types stay in sync:
#       - id: integer primary key, indexed and auto-incremented
#       - name: required String(255), unique so two products cannot share a name
#       - price: required Float
