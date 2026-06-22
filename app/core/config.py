import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "Narbus Control API"
    
    # ---------------------------------------------------------
    # CONFIGURACION DE BASE DE DATOS
    # ---------------------------------------------------------
    
    # --- BASE DE DATOS ---
    # Prioridad: DATABASE_URL (Env/Cloud) -> DEV_DATABASE_URL (Local) -> PROD_DATABASE_URL (Compatibilidad) -> SQLite
    DATABASE_URL: str = os.getenv("DATABASE_URL")
    DATABASE_SOURCE: str = "DATABASE_URL"
    if not DATABASE_URL:
        DATABASE_URL = os.getenv("DEV_DATABASE_URL")
        DATABASE_SOURCE = "DEV_DATABASE_URL"
    if not DATABASE_URL:
        DATABASE_URL = os.getenv("PROD_DATABASE_URL")
        DATABASE_SOURCE = "PROD_DATABASE_URL"
    
    # Debug para Cloud Run (aparecerá en los logs)
    if DATABASE_URL:
        print(f"[CONFIG] Base de datos encontrada en {DATABASE_SOURCE}: {DATABASE_URL[:15]}...")
    else:
        print("[CONFIG] WARNING: DATABASE_URL no encontrada en el entorno. Usando SQLite por defecto.")
        DATABASE_URL = "sqlite:///./test.db"

    SECRET_KEY: str = os.getenv("SECRET_KEY", "clave_secreta_para_firmar_tokens")
    ALGORITHM: str = "HS256"

    # GitHub Actions: token queda solo en backend. Formato:
    # backend=owner/repo:workflow.yml:main,frontend=owner/repo:deploy.yml:main
    GITHUB_ACTIONS_TOKEN: str | None = os.getenv("GITHUB_ACTIONS_TOKEN")
    GITHUB_WORKFLOW_TARGETS: str = os.getenv("GITHUB_WORKFLOW_TARGETS", "")

settings = Settings()
