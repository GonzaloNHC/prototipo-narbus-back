from datetime import date
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.modules.custodia.controller.custodia_controller import CustodiaController
from app.modules.custodia.schemas.custodia_schema import CustodiaResponse
from app.modules.encomiendas.repository.encomienda_repository import EncomiendaRepository


router = APIRouter(prefix="/custodia", tags=["Custodia"])


@router.get("/", response_model=List[CustodiaResponse])
def get_encomiendas(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """
    Obtiene el listado de registros de custodia paginado.
    """
    controller = CustodiaController(db)
    return controller.get_encomiendas(skip=skip, limit=limit)


@router.get("/fecha", response_model=List[CustodiaResponse])
def get_encomiendas_by_date(
    fecha_inicio: date = Query(..., description="Fecha de inicio (YYYY-MM-DD)"),
    fecha_fin: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD). Si no se provee, se usa la fecha de inicio."),
    db: Session = Depends(get_db),
):
    """
    Obtiene registros de custodia filtrados por un rango de fechas.
    """
    if fecha_fin is None:
        fecha_fin = fecha_inicio

    controller = CustodiaController(db)
    return controller.get_encomiendas_by_date(fecha_inicio, fecha_fin)


@router.get("/encargos", response_model=List[Dict[str, Any]])
def get_encargos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    search: Optional[str] = Query(None, description="Busca por codigo, folio, origen, destino, remitente, destinatario o estado si esas columnas existen."),
    db: Session = Depends(get_db),
):
    """
    Obtiene encargos/encomiendas desde public.encomiendas.
    """
    return EncomiendaRepository(db).list(skip=skip, limit=limit, search=search)["items"]


@router.get("/encargos/fecha", response_model=List[Dict[str, Any]])
def get_encargos_by_date(
    fecha_inicio: date = Query(..., description="Fecha de inicio (YYYY-MM-DD)"),
    fecha_fin: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD). Si no se provee, se usa la fecha de inicio."),
    skip: int = Query(0, ge=0),
    limit: int = Query(500, ge=1, le=5000),
    db: Session = Depends(get_db),
):
    """
    Obtiene encargos/encomiendas filtrados por rango de fechas.
    """
    if fecha_fin is None:
        fecha_fin = fecha_inicio

    return EncomiendaRepository(db).list(
        skip=skip,
        limit=limit,
        fecha_inicio=str(fecha_inicio),
        fecha_fin=str(fecha_fin),
    )["items"]
