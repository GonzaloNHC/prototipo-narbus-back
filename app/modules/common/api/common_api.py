from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.core.deps import get_db
from app.modules.common.repository.common_repository import CommonRepository

router = APIRouter(prefix="/common", tags=["Common"])

# Definimos esquemas simples para Swagger
class ConductorSelector(BaseModel):
    id: int
    nombre: str
    apellido: Optional[str] = None

class BusSelector(BaseModel):
    id: int
    n_bus: Optional[str] = None
    patente: Optional[str] = None

@router.get("/conductores", response_model=List[ConductorSelector])
def get_conductores(db: Session = Depends(get_db)):
    """Retorna el catálogo de conductores para selectores."""
    return CommonRepository.get_conductores(db)

@router.get("/buses", response_model=List[BusSelector])
def get_buses(db: Session = Depends(get_db)):
    """Retorna el catálogo de buses para selectores."""
    return CommonRepository.get_buses(db)

@router.get("/trayectos", response_model=List[str])
def get_trayectos(db: Session = Depends(get_db)):
    """Retorna la lista única de trayectos activos."""
    return CommonRepository.get_trayectos(db)

@router.get("/clasificaciones", response_model=List[str])
def get_clasificaciones(db: Session = Depends(get_db)):
    """Retorna la lista única de clasificaciones de viaje activas."""
    return CommonRepository.get_clasificaciones(db)

@router.get("/trayectos-nombres", response_model=List[str])
def get_trayectos_nombres(db: Session = Depends(get_db)):
    """Retorna la lista completa de nombres únicos de la columna 'nombre' en la vista de viajes."""
    return CommonRepository.get_trayectos_nombres(db)

@router.get("/horas-salida", response_model=List[str])
def get_horas_salida(db: Session = Depends(get_db)):
    """Retorna la lista única de horas de salida desde la vista de viajes."""
    return CommonRepository.get_horas_salida(db)
