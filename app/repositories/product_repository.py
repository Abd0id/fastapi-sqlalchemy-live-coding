# Repository layer: CRUD operations on the Product entity in the database
# Only talks to the database with entities: no DTOs, no HTTP, no business rules
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

# TODO: Bring in get_db from app.db.session and Product from app.models.product

# TODO: Create ProductRepository receiving db: Session in __init__
# TODO: create: add, commit, and refresh (to populate generated id); on SQLAlchemyError, rollback and re-raise
# TODO: get_all: run a 2.0 select(Product) query via db.scalars(...).all()
# TODO: get_by_id: fetch by primary key using db.get(Product, product_id)
# TODO: get_by_name: run select(Product).where(...) via db.scalars(...).first() to help detect duplicates
# TODO: update: commit and refresh the modified entity; rollback and re-raise on SQLAlchemyError
# TODO: delete: db.delete and commit; rollback and re-raise on SQLAlchemyError
# TODO: Write get_product_repository provider injecting db: Session = Depends(get_db)
