import os
from typing import Generator

from fastapi import HTTPException
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool
from app.core.config import settings

# Default to settings.DATABASE_URL if PAGOVACACIONES_DATABASE_URL is not set
PAGOVACACIONES_DATABASE_URL = os.getenv("PAGOVACACIONES_DATABASE_URL")
if not PAGOVACACIONES_DATABASE_URL or "mysql" in PAGOVACACIONES_DATABASE_URL:
    PAGOVACACIONES_DATABASE_URL = settings.DATABASE_URL

pagovacaciones_engine = None
PagovacacionesSessionLocal = None

if PAGOVACACIONES_DATABASE_URL:
    # Check if we are connecting to PostgreSQL or MySQL to set appropriate engine args
    engine_kwargs = {
        "poolclass": NullPool,
        "pool_pre_ping": True,
    }
    if "postgresql" in PAGOVACACIONES_DATABASE_URL:
        engine_kwargs["connect_args"] = {"connect_timeout": 10}
    else:
        engine_kwargs["connect_args"] = {"connect_timeout": 10}
        
    pagovacaciones_engine = create_engine(
        PAGOVACACIONES_DATABASE_URL,
        **engine_kwargs
    )
    PagovacacionesSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=pagovacaciones_engine,
    )

# --- CONFIGURACION DE TRANSPORTES ESPECIALES ---
TRANSPORTES_DATABASE_URL = os.getenv("TRANSPORTES_DATABASE_URL")
if not TRANSPORTES_DATABASE_URL:
    if PAGOVACACIONES_DATABASE_URL == settings.DATABASE_URL:
        TRANSPORTES_DATABASE_URL = settings.DATABASE_URL
    elif PAGOVACACIONES_DATABASE_URL:
        TRANSPORTES_DATABASE_URL = PAGOVACACIONES_DATABASE_URL.replace("igillai1_pagovacaciones", "igillai1_transportes")

transportes_engine = None
TransportesSessionLocal = None

if TRANSPORTES_DATABASE_URL:
    engine_kwargs = {
        "poolclass": NullPool,
        "pool_pre_ping": True,
    }
    if "postgresql" in TRANSPORTES_DATABASE_URL:
        engine_kwargs["connect_args"] = {"connect_timeout": 10}
    else:
        engine_kwargs["connect_args"] = {"connect_timeout": 10}

    transportes_engine = create_engine(
        TRANSPORTES_DATABASE_URL,
        **engine_kwargs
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
        # If it is PostgreSQL, route queries to schema
        if "postgresql" in str(pagovacaciones_engine.url):
            db.execute(text("SET search_path TO igillai1_pagovacaciones, public"))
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
        # If it is PostgreSQL, route queries to schema
        if "postgresql" in str(transportes_engine.url):
            db.execute(text("SET search_path TO igillai1_transportes, public"))
        yield db
    finally:
        db.close()

