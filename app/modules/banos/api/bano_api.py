from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date
from typing import List, Optional
from app.core.deps import get_db
from app.modules.banos.controller.bano_controller import BanoController
from app.modules.banos.schemas.bano_schema import BanoResponse

router = APIRouter(prefix="/banos", tags=["Baños"])

@router.get("/", response_model=List[BanoResponse])
def get_banos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """
    Obtiene el listado de registros de baños paginado.
    """
    controller = BanoController(db)
    return controller.get_banos(skip=skip, limit=limit)

@router.get("/fecha", response_model=List[BanoResponse])
def get_banos_by_date(
    fecha_inicio: date = Query(..., description="Fecha de inicio (YYYY-MM-DD)"),
    fecha_fin: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD). Si no se provee, se usa la fecha de inicio."),
    db: Session = Depends(get_db)
):
    """
    Obtiene registros de baños filtrados por un rango de fechas.
    """
    if fecha_fin is None:
        fecha_fin = fecha_inicio
    
    controller = BanoController(db)
    return controller.get_banos_by_date(fecha_inicio, fecha_fin)
