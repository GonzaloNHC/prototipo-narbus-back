import os
from fastapi import FastAPI, Depends
from sqlalchemy import text, select
from app.core.database import engine, AsyncSessionLocal
from fastapi.middleware.cors import CORSMiddleware
import asyncio
# === Routers ===
from app.modules.gestion_usuario.controller.authController import router as auth_router
from app.modules.gestion_usuario.controller.userController import router as user_router

# En main.py, agrega esto:
from app.api.v1.endpoints import analisis, boletos
from app.modules.petroleo.api.petroleo_api import router as petroleo_router
from app.modules.viajes.api.viajes_api import router as viajes_router
from app.modules.common.api.common_api import router as common_router
# from app.modules.feedback.api.feedback_api import router as feedback_router
# from app.modules.custodia.api.custodia_api import router as custodia_router
# from app.modules.banos.api.bano_api import router as bano_router
# from app.modules.sernac_reclamos.api.sernac_api import router as sernac_router
# from app.modules.finanzas.api.finanzas_api import router as finanzas_router
# from app.modules.peajes.api.peajes_api import router as peajes_router
# from app.modules.encomiendas.api.encomienda_api import router as encomiendas_router
# from app.modules.taller.api.taller_api import router as taller_router
# from app.modules.pagovacaciones.api.pagovacaciones_api import router as pagovacaciones_router
# from app.modules.workflows.api.workflows_api import router as workflows_router
# from app.modules.transportes.api.transportes_api import router as transportes_router
from app.core.deps import check_role
from app.modules.gestion_usuario.models.rol import Role
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI(title="Narbus Control API", debug=True)

# =============================
#   CORS CONFIG
# =============================
origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://localhost:5174",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
    "https://frontend-narbus-614094213329.europe-west1.run.app",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"https://.*narbus.*\.run\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Mount uploads directory to serve static files (PDFs)
if not os.path.exists("uploads"):
    os.makedirs("uploads")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


# ============================
#   STARTUP & BACKGROUND TASKS
# ============================
background_tasks = set()

async def keep_db_alive():
    """
    Tarea en segundo plano para evitar que la base de datos de Neon entre en
    estado de suspensión (cold start) en su plan gratuito (suspensión tras 5 min de inactividad).
    Realiza un ping ligero (SELECT 1) cada 3 minutos (180 segundos).
    """
    print("\n[KEEP-ALIVE] Iniciando tarea en segundo plano para mantener activa la base de datos de Neon...")
    while True:
        try:
            await asyncio.sleep(180)
            async with AsyncSessionLocal() as session:
                await session.execute(text("SELECT 1"))
                print("[KEEP-ALIVE] Ping exitoso a Neon (SELECT 1).")
        except asyncio.CancelledError:
            print("[KEEP-ALIVE] Tarea de keep-alive cancelada.")
            break
        except Exception as e:
            print(f"[KEEP-ALIVE] Error al hacer ping a la base de datos: {str(e)}")

@app.on_event("startup")
def startup_event():
    print("\n[INFO] Servidor iniciando...\n")
    
    # Iniciar la tarea de mantener activa la base de datos
    task = asyncio.create_task(keep_db_alive())
    background_tasks.add(task)
    task.add_done_callback(background_tasks.discard)
    
    try:
        if engine.dialect.name == "postgresql":
            print("[DB] Creando índices de optimización para finanzas...")
            with engine.begin() as conn:
                conn.execute(text("CREATE INDEX IF NOT EXISTS idx_informe_analisis_mensual_empresa_id ON raw.informe_analisis_mensual(empresa_id)"))
                conn.execute(text("CREATE INDEX IF NOT EXISTS idx_informe_analisis_mensual_cuenta_clean ON raw.informe_analisis_mensual(replace(cuenta, ' ', ''))"))
                conn.execute(text("CREATE INDEX IF NOT EXISTS idx_informe_analisis_mensual_tipo ON raw.informe_analisis_mensual(tipo)"))
            print("[DB] Índices optimizados verificados/creados.")
    except Exception as e:
        print(f"[DB] Error creando índices en startup: {str(e)}")

@app.get("/")
def read_root():
    return {"message": "API Narbus Operacional - Módulo Petroleo"}

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    import json
    body_bytes = b""
    try:
        body_bytes = await request.body()
    except Exception:
        pass
    
    body_str = ""
    try:
        body_str = body_bytes.decode("utf-8")
    except Exception:
        body_str = str(body_bytes)
        
    error_info = {
        "errors": exc.errors(),
        "body": body_str
    }
    
    # Escribir el error en un archivo local para que el desarrollador pueda inspeccionarlo fácilmente
    try:
        with open("validation_error.log", "w", encoding="utf-8") as f:
            f.write(f"=== ERROR DE VALIDACION 422 ===\n")
            f.write(f"Body enviado:\n{body_str}\n\n")
            f.write(f"Errores reportados por Pydantic:\n{json.dumps(exc.errors(), indent=2)}\n")
    except Exception as log_err:
        print(f"No se pudo escribir el archivo de log: {log_err}")
        
    print(f"\n[422 VALIDATION ERROR] {exc.errors()}\n")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": body_str}
    )

app.include_router(boletos.router, prefix="/api/v1", dependencies=[Depends(check_role([Role.ADMIN, Role.ANALISTA_FLOTA]))])
app.include_router(analisis.router, prefix="/api/v1", dependencies=[Depends(check_role([Role.ADMIN, Role.ANALISTA_FLOTA, Role.SERVICIO_CLIENTE]))])
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(petroleo_router, prefix="/api/v1")
app.include_router(viajes_router, prefix="/api/v1")
app.include_router(common_router, prefix="/api/v1", dependencies=[Depends(check_role([Role.ADMIN, Role.ANALISTA_FLOTA, Role.SERVICIO_CLIENTE]))])
# app.include_router(feedback_router, prefix="/api/v1")
# app.include_router(custodia_router, prefix="/api/v1", dependencies=[Depends(check_role([Role.ADMIN, Role.ANALISTA_FLOTA]))])
# app.include_router(bano_router, prefix="/api/v1", dependencies=[Depends(check_role([Role.ADMIN, Role.ANALISTA_FLOTA]))])
# app.include_router(sernac_router, prefix="/api/v1")
# app.include_router(finanzas_router, prefix="/api/v1")
# app.include_router(peajes_router, prefix="/api/v1")
# app.include_router(encomiendas_router, prefix="/api/v1")
# app.include_router(taller_router, prefix="/api/v1")
# app.include_router(pagovacaciones_router, prefix="/api/v1")
# app.include_router(workflows_router, prefix="/api/v1")
# app.include_router(transportes_router, prefix="/api/v1", dependencies=[Depends(check_role([Role.ADMIN, Role.ANALISTA_FLOTA]))])

