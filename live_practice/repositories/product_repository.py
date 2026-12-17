# Repository layer: CRUD operations on the Product entity in the database
# Only talks to the database with entities: no DTOs, no HTTP, no business rules
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from live_practice.db.session import get_db
from live_practice.models.product import Product


class ProductRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, product: Product) -> Product:
        try:
            self.db.add(product)
            self.db.commit()
            self.db.refresh(product)
            return product
        except SQLAlchemyError:
            self.db.rollback()
            raise

    def get_all(self) -> list[Product]:
        stmt = select(Product).order_by(Product.id)
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, product_id: int) -> Product | None:
        return self.db.get(Product, product_id)

    def get_by_name(self, name: str) -> Product | None:
        stmt = select(Product).where(Product.name == name)
        return self.db.scalars(stmt).first()

    def update(self, product: Product) -> Product:
        try:
            self.db.commit()
            self.db.refresh(product)
            return product
        except SQLAlchemyError:
            self.db.rollback()
            raise

    def delete(self, product: Product) -> None:
        try:
            self.db.delete(product)
            self.db.commit()
        except SQLAlchemyError:
            self.db.rollback()
            raise


def get_product_repository(db: Session = Depends(get_db)) -> ProductRepository:
    return ProductRepository(db)
