import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. Cargar las variables del archivo .env
# Esto busca un archivo llamado .env en el directorio actual
load_dotenv()

from app.core.config import settings

# 2. Obtener la ruta desde settings
db_path = settings.DATABASE_URL

if not db_path:
    raise ValueError("ERROR: No se encontró la URL de la base de datos en la configuración.")

SQLALCHEMY_DATABASE_URL = db_path

# Si el URL no es una ruta absoluta o relativa de archivo (contiene ://), se usa tal cual
# Si es una ruta (contiene barras pero no ://), se asume SQLite
if SQLALCHEMY_DATABASE_URL and "://" not in SQLALCHEMY_DATABASE_URL:
    SQLALCHEMY_DATABASE_URL = f"sqlite:///{SQLALCHEMY_DATABASE_URL}"

from sqlalchemy.pool import NullPool

# 4. Crear el Engine
connect_args = {}
engine_kwargs = {}

# Si es SQLite
if SQLALCHEMY_DATABASE_URL and SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
    engine_kwargs = {
        "connect_args": connect_args
    }
else:
    # Para PostgreSQL (Neon) en Cloud Run:
    # 1. Aumentamos el timeout a 10 segundos
    connect_args = {"connect_timeout": 10}
    # 2. Usamos NullPool para que no se guarden conexiones viejas que den error de SSL
    engine_kwargs = {
        "connect_args": connect_args,
        "poolclass": NullPool,
        "pool_pre_ping": True
    }

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    **engine_kwargs
)

# 5. Configurar la sesión y la base
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 6. Dependencia para la Inyección de Dependencias en FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
