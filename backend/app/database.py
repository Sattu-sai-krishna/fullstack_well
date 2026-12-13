import os
import time
from threading import Lock
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException

Base = declarative_base()
_engine = None
_retry = 0
_lock = Lock()


def storage_ready():
    global _engine, _retry
    url = os.getenv("DATABASE_URL", "").replace("postgres://", "postgresql://", 1)
    if not url:
        return False
    with _lock:
        if time.monotonic() < _retry:
            return False
        try:
            if _engine is None:
                options = {"connect_timeout": 3} if url.startswith("postgresql") else {}
                engine = create_engine(url, pool_pre_ping=True, connect_args=options)
                Base.metadata.create_all(engine)
                _engine = engine
            else:
                with _engine.connect() as conn:
                    conn.exec_driver_sql("SELECT 1")
            return True
        except (SQLAlchemyError, ValueError, ImportError):
            _retry = time.monotonic() + 60
            return False


def get_db():
    if not storage_ready():
        raise HTTPException(503, "History unavailable. Use scenario comparison.")
    try:
        with Session(_engine) as db:
            yield db
    except SQLAlchemyError:
        raise HTTPException(503, "History unavailable")
