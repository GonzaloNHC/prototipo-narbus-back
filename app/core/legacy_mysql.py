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

# --- CONFIGURACION DE TRANSPORTES ESPECIALES ---
TRANSPORTES_DATABASE_URL = os.getenv("TRANSPORTES_DATABASE_URL")
if not TRANSPORTES_DATABASE_URL and PAGOVACACIONES_DATABASE_URL:
    TRANSPORTES_DATABASE_URL = PAGOVACACIONES_DATABASE_URL.replace("igillai1_pagovacaciones", "igillai1_transportes")

transportes_engine = None
TransportesSessionLocal = None

if TRANSPORTES_DATABASE_URL:
    transportes_engine = create_engine(
        TRANSPORTES_DATABASE_URL,
        poolclass=NullPool,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 10},
    )
    TransportesSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=transportes_engine,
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


def get_transportes_db() -> Generator[Session, None, None]:
    if TransportesSessionLocal is None:
        raise HTTPException(
            status_code=503,
            detail="TRANSPORTES_DATABASE_URL no esta configurada o no se pudo derivar",
        )

    db = TransportesSessionLocal()
    try:
        yield db
    finally:
        db.close()

