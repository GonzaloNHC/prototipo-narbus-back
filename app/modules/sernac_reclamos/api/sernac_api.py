from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import SessionLocal
from app.core.deps import check_role
from app.modules.gestion_usuario.models.rol import Role
from app.modules.sernac_reclamos.controller.sernac_controller import SernacController
from app.modules.sernac_reclamos.schemas.sernac_schema import SernacReclamo, SernacReclamoCreate, SernacReclamoUpdate, SernacEvidencia, SernacRespuestaEvidencia

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

router = APIRouter(
    prefix="/sernac", 
    tags=["SERNAC Reclamos"],
    dependencies=[Depends(check_role([Role.ADMIN, Role.SERVICIO_CLIENTE]))]
)

@router.post("/upload", response_model=SernacReclamo)
async def upload_sernac_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    controller = SernacController(db)
    return await controller.process_pdf_upload(file)

@router.post("/", response_model=SernacReclamo)
def create_sernac_reclamo(reclamo: SernacReclamoCreate, db: Session = Depends(get_db)):
    controller = SernacController(db)
    return controller.create_reclamo(reclamo.model_dump())

@router.get("/", response_model=List[SernacReclamo])
def list_sernac_reclamos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    controller = SernacController(db)
    return controller.get_all_reclamos(skip, limit)

@router.get("/{reclamo_id}", response_model=SernacReclamo)
def get_sernac_reclamo(reclamo_id: int, db: Session = Depends(get_db)):
    controller = SernacController(db)
    reclamo = controller.get_reclamo_by_id(reclamo_id)
    if not reclamo:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Reclamo no encontrado")
    return reclamo

@router.patch("/{reclamo_id}", response_model=SernacReclamo)
def update_sernac_reclamo(reclamo_id: int, update_data: SernacReclamoUpdate, db: Session = Depends(get_db)):
    controller = SernacController(db)
    return controller.update_reclamo(reclamo_id, update_data.model_dump(exclude_unset=True))

@router.delete("/{reclamo_id}")
def delete_sernac_reclamo(reclamo_id: int, db: Session = Depends(get_db)):
    controller = SernacController(db)
    return controller.delete_reclamo(reclamo_id)

# --- Evidencias del Reclamo ---

@router.post("/{reclamo_id}/evidencias", response_model=SernacEvidencia)
async def upload_evidencia(reclamo_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    controller = SernacController(db)
    return await controller.upload_evidencia(reclamo_id, file)

@router.delete("/evidencias/{evidencia_id}")
def delete_evidencia(evidencia_id: int, db: Session = Depends(get_db)):
    controller = SernacController(db)
    return controller.delete_evidencia(evidencia_id)

# --- Evidencias de la Respuesta (Resolución) ---

@router.post("/{reclamo_id}/respuesta-evidencias", response_model=SernacRespuestaEvidencia)
async def upload_respuesta_evidencia(reclamo_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    controller = SernacController(db)
    return await controller.upload_respuesta_evidencia(reclamo_id, file)

@router.delete("/respuesta-evidencias/{evidencia_id}")
def delete_respuesta_evidencia(evidencia_id: int, db: Session = Depends(get_db)):
    controller = SernacController(db)
    return controller.delete_respuesta_evidencia(evidencia_id)
