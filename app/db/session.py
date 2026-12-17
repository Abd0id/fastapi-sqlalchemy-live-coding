# SQLAlchemy 2.0 engine and session setup, plus session injection via Depends()
from collections.abc import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

# TODO: Read DATABASE_URL from the shared settings instead of hard-coding it
# TODO: Create the engine (connection pool); for SQLite, pass connect_args with check_same_thread disabled
#       because FastAPI may handle a single request across different worker threads
# TODO: Configure SessionLocal via sessionmaker with autocommit and autoflush disabled and bound to the engine,
#       so database interactions are explicit and we decide when to flush or commit
# TODO: Write the get_db generator dependency: open a session, yield it inside try,
#       rollback and re-raise if an exception occurs, and always close it in finally
