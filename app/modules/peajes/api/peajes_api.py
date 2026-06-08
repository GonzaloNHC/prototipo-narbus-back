from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.deps import get_db
from app.modules.peajes.schemas.peajes_schemas import PeajeRegistro, PeajeRegistro2, Peaje, TSC, PeajeStats, RazonSocialResponse
from app.modules.peajes.repository.peajes_repository import PeajesRepository

router = APIRouter(prefix="/peajes", tags=["Peajes"])

@router.get("/", response_model=List[Peaje])
def get_peajes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return PeajesRepository.get_peajes(db, skip=skip, limit=limit)

@router.get("/registros", response_model=List[PeajeRegistro])
def get_peajes_registros(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return PeajesRepository.get_registros(db, skip=skip, limit=limit)

@router.get("/registros2", response_model=List[PeajeRegistro2])
def get_peajes_registros2(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return PeajesRepository.get_registros2(db, skip=skip, limit=limit)

@router.get("/tsc", response_model=List[TSC])
def get_tsc_list(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return PeajesRepository.get_tsc(db, skip=skip, limit=limit)

@router.get("/tsc/{id_tarjeta}", response_model=TSC)
def get_tsc_by_id(id_tarjeta: int, db: Session = Depends(get_db)):
    tsc = PeajesRepository.get_tsc_by_id(db, id_tarjeta)
    if not tsc:
        raise HTTPException(status_code=404, detail="Tarjeta TSC no encontrada")
    return tsc

@router.get("/empresas", response_model=List[RazonSocialResponse])
def get_peajes_empresas(
    anio: Optional[int] = None,
    mes: Optional[int] = None,
    db: Session = Depends(get_db)
):
    return PeajesRepository.get_empresas(db, anio=anio, mes=mes)

@router.get("/stats", response_model=PeajeStats)
def get_peajes_stats(
    anio: Optional[int] = None, 
    mes: Optional[int] = None, 
    empresa_id: Optional[int] = None, 
    db: Session = Depends(get_db)
):
    return PeajesRepository.get_stats(db, anio=anio, mes=mes, empresa_id=empresa_id)
