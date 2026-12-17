# SQLAlchemy 2.0 engine and session setup, plus session injection via Depends()
from collections.abc import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from live_practice.core.config import settings

# SQLite needs check_same_thread=False because FastAPI can handle requests across worker threads
connect_args = (
    {"check_same_thread": False}
    if settings.DATABASE_URL.startswith("sqlite")
    else {}
)

engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)

# Disable autocommit and autoflush so we explicitly control transaction boundaries
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Yield one database session per HTTP request, rolling back on error and always closing."""
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
