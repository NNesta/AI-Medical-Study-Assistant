from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

# SQLite needs this flag because, by default, it only allows a connection
# to be used from the thread that created it - FastAPI serves requests
# from a thread pool, so we relax that restriction. Other databases
# (Postgres, MySQL, ...) don't need this and simply ignore the option.
connect_args = (
    {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
)

engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
