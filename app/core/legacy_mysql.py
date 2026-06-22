import os
from typing import Generator

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool


PAGOVACACIONES_DATABASE_URL = os.getenv("PAGOVACACIONES_DATABASE_URL") or os.getenv(
    "MYSQL_PAGOVACACIONES_URL"
)

pagovacaciones_engine = None
PagovacacionesSessionLocal = None

if PAGOVACACIONES_DATABASE_URL:
    pagovacaciones_engine = create_engine(
        PAGOVACACIONES_DATABASE_URL,
        poolclass=NullPool,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 10},
    )
    PagovacacionesSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=pagovacaciones_engine,
    )


def get_pagovacaciones_db() -> Generator[Session, None, None]:
    if PagovacacionesSessionLocal is None:
        raise HTTPException(
            status_code=503,
            detail="PAGOVACACIONES_DATABASE_URL no esta configurada",
        )

    db = PagovacacionesSessionLocal()
    try:
        yield db
    finally:
        db.close()
