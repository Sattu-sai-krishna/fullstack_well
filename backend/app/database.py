import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Example: postgresql://wellness_user:wellness_pass@localhost:5432/wellness_db
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://wellness_user:wellness_pass@db:5432/wellness_db",
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
