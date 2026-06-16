from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.deps import check_role
from app.core.legacy_mysql import get_pagovacaciones_db
from app.modules.gestion_usuario.models.rol import Role
from app.modules.pagovacaciones.repository.pagovacaciones_repository import (
    PagovacacionesRepository,
)
from app.modules.pagovacaciones.schemas.pagovacaciones_schema import (
    PagovacacionesColumn,
    PagovacacionesHealth,
    PagovacacionesRowsResponse,
    PagovacacionesTable,
)

router = APIRouter(
    prefix="/pagovacaciones",
    tags=["Pago Vacaciones"],
    dependencies=[Depends(check_role([Role.ADMIN, Role.ANALISTA_FLOTA]))],
)


def _repo(db: Session) -> PagovacacionesRepository:
    return PagovacacionesRepository(db)


@router.get("/health", response_model=PagovacacionesHealth)
def health(db: Session = Depends(get_pagovacaciones_db)):
    return _repo(db).health()


@router.get("/tables", response_model=list[PagovacacionesTable])
def list_tables(db: Session = Depends(get_pagovacaciones_db)):
    return _repo(db).list_tables()


@router.get("/tables/{table_name}/columns", response_model=list[PagovacacionesColumn])
def list_columns(table_name: str, db: Session = Depends(get_pagovacaciones_db)):
    try:
        return _repo(db).list_columns(table_name)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/tables/{table_name}/rows", response_model=PagovacacionesRowsResponse)
def get_rows(
    table_name: str,
    limit: int = Query(100, ge=1, le=5000),
    offset: int = Query(0, ge=0),
    order_by: Optional[str] = Query(None),
    anio: Optional[int] = Query(None, ge=1900, le=2100),
    mes: Optional[int] = Query(None, ge=1, le=12),
    date_column: Optional[str] = Query(None),
    db: Session = Depends(get_pagovacaciones_db),
):
    try:
        return _repo(db).get_rows(
            table_name=table_name,
            limit=limit,
            offset=offset,
            order_by=order_by,
            anio=anio,
            mes=mes,
            date_column=date_column,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
