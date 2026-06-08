from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional, List

from app.core.deps import get_db, check_role
from app.modules.gestion_usuario.models.rol import Role
from app.modules.petroleo.schemas.petroleo_schema import BusReport, GeneralReport, PetroleoEntry, PetroleoViajeFlattened, PetroleoVersusResponse
from app.modules.petroleo.schemas.scania_schema import ScaniaListResponse
from app.modules.petroleo.controller.petroleo_controller import PetroleoController

router = APIRouter(
    prefix="/petroleo", 
    tags=["Petróleo"],
    dependencies=[Depends(check_role([Role.ADMIN, Role.ANALISTA_FLOTA]))]
)

@router.get("/general", response_model=List[PetroleoEntry])
def get_general_report(
    start_date: Optional[date] = Query(None, description="Fecha de inicio (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD)"),
    skip: int = Query(0, ge=0, description="Número de registros a saltar"),
    limit: int = Query(10000, ge=1, le=10000, description="Número máximo de registros a retornar"),
    db: Session = Depends(get_db)
):
    """
    Retorna el informe general de la flota con paginación.
    """
    return PetroleoController.get_general_report(db, start_date, end_date, skip=skip, limit=limit)



@router.get("/versus", response_model=PetroleoVersusResponse)
def get_comparison_report(
    n_bus1: str = Query(..., description="Número del primer bus"),
    n_bus2: str = Query(..., description="Número del segundo bus"),
    start_date: Optional[date] = Query(None, description="Fecha de inicio (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    Retorna un reporte comparativo entre dos buses para gráficos y tablas.
    """
    return PetroleoController.get_comparison_report(db, n_bus1, n_bus2, start_date, end_date)

@router.get("/bus/{n_bus}", response_model=BusReport)
def get_bus_report(
    n_bus: str,
    start_date: Optional[date] = Query(None, description="Fecha de inicio (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    Retorna el informe específico para un bus por su número oficial.
    """
    report = PetroleoController.get_bus_report(db, n_bus, start_date, end_date)
    if not report:
        raise HTTPException(
            status_code=404, 
            detail=f"No se encontraron datos para el bus N° {n_bus} en el rango especificado"
        )
    return report

@router.get("/clasificacion/{clasificacion}", response_model=List[PetroleoEntry])
def get_report_by_clasificacion(
    clasificacion: str,
    start_date: Optional[date] = Query(None, description="Fecha de inicio (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD)"),
    skip: int = Query(0, ge=0, description="Número de registros a saltar"),
    limit: int = Query(10000, ge=1, le=10000, description="Número máximo de registros a retornar"),
    db: Session = Depends(get_db)
):
    """
    Retorna el informe filtrado por la clasificación de la ruta.
    """
    return PetroleoController.get_report_by_clasificacion(db, clasificacion, start_date, end_date, skip=skip, limit=limit)

@router.get("/scania", response_model=ScaniaListResponse)
def get_scania_report(
    start_date: Optional[date] = Query(None, description="Fecha de inicio (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(1000, ge=1, le=5000),
    db: Session = Depends(get_db)
):
    """
    Retorna los datos de telemetría Scania GENERAL (sin filtro de vehículo).
    """
    return PetroleoController.get_scania_report(db, None, start_date, end_date, skip=skip, limit=limit)

@router.get("/scania/bus/{vehiculo}", response_model=ScaniaListResponse)
def get_scania_report_by_bus(
    vehiculo: str,
    start_date: Optional[date] = Query(None, description="Fecha de inicio (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(1000, ge=1, le=5000),
    db: Session = Depends(get_db)
):
    """
    Retorna los datos de telemetría Scania para un BUS ESPECÍFICO.
    """
    return PetroleoController.get_scania_report(db, vehiculo, start_date, end_date, skip=skip, limit=limit)



