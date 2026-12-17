# Product entity defined with modern SQLAlchemy 2.0 syntax
from sqlalchemy import CheckConstraint, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from live_practice.db.base import Base


class Product(Base):
    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("price >= 0", name="check_product_price_non_negative"),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True, index=True, autoincrement=True
    )
    name: Mapped[str] = mapped_column(
        String(255), nullable=False, unique=True
    )
    price: Mapped[float] = mapped_column(Float, nullable=False)
