from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool
from app.core.config import settings
import re

# 1. Obtener la URL desde settings
SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

# 2. Configurar el prefijo para SQLite si es necesario
if SQLALCHEMY_DATABASE_URL and "://" not in SQLALCHEMY_DATABASE_URL:
    SQLALCHEMY_DATABASE_URL = f"sqlite:///{SQLALCHEMY_DATABASE_URL}"

# 3. Determinar connect_args
connect_args = {}
engine_kwargs = {}

if SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
    engine_kwargs = {"connect_args": connect_args}
else:
    # Optimización para Neon + Cloud Run
    connect_args = {
        "connect_timeout": 10,
        "client_encoding": "utf8",
    }
    if "neon.tech" in SQLALCHEMY_DATABASE_URL:
        connect_args.update({
            "gssencmode": "disable",
            "options": "-c datestyle=DMY",
        })
    engine_kwargs = {
        "connect_args": connect_args,
        "poolclass": NullPool,
        "pool_pre_ping": True
    }

# 4. Crear el Engine (Síncrono)
engine = create_engine(SQLALCHEMY_DATABASE_URL, **engine_kwargs)

# 5. Configurar la sesión y la base (Síncrono)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 6. Crear el ASYNC Engine (Asíncrono)
# Modificar la URL para que sea compatible con asyncpg
if SQLALCHEMY_DATABASE_URL.startswith("postgresql://"):
    ASYNC_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)
elif SQLALCHEMY_DATABASE_URL.startswith("sqlite:///"):
    ASYNC_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace("sqlite:///", "sqlite+aiosqlite:///", 1)
else:
    # Si es otra cosa, la dejamos igual
    ASYNC_DATABASE_URL = SQLALCHEMY_DATABASE_URL

# Limpiar parámetros que ensucian la URL asíncrona
ASYNC_DATABASE_URL = re.sub(r"\?.*$", "", ASYNC_DATABASE_URL)

async_connect_args = {}
if ASYNC_DATABASE_URL.startswith("postgresql+asyncpg"):
    if "neon.tech" in SQLALCHEMY_DATABASE_URL:
        async_connect_args = {
            "server_settings": {"datestyle": "DMY"},
            "command_timeout": 15,
            "ssl": "require"
        }
    else:
        async_connect_args = {
            "command_timeout": 15,
            "ssl": False
        }

async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=False,
    connect_args=async_connect_args
)

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)
