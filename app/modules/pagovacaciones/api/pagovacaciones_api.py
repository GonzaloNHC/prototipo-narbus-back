import csv
import io
from typing import Any, Dict, Optional

from fastapi import APIRouter, Body, Depends, File, HTTPException, Query, UploadFile
from openpyxl import load_workbook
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


@router.post("/vacation-payments", response_model=Dict[str, Any])
def create_vacation_payment(
    payload: Dict[str, Any] = Body(...),
    db: Session = Depends(get_pagovacaciones_db),
):
    try:
        return _repo(db).create_vacation_payment(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/vacation-payments/{payment_id}", response_model=Dict[str, Any])
def update_vacation_payment(
    payment_id: int,
    payload: Dict[str, Any] = Body(...),
    db: Session = Depends(get_pagovacaciones_db),
):
    try:
        return _repo(db).update_vacation_payment(payment_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=404 if "no encontrado" in str(exc) else 400, detail=str(exc)) from exc


@router.delete("/vacation-payments/{payment_id}", response_model=Dict[str, Any])
def delete_vacation_payment(
    payment_id: int,
    db: Session = Depends(get_pagovacaciones_db),
):
    try:
        return _repo(db).delete_vacation_payment(payment_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/employees/import", response_model=Dict[str, Any])
async def import_employees(
    file: UploadFile = File(...),
    db: Session = Depends(get_pagovacaciones_db),
):
    filename = (file.filename or "").lower()
    content = await file.read()
    try:
        rows = _parse_employee_import_file(filename, content)
        if not rows:
            raise ValueError("El archivo no contiene filas para importar")
        return _repo(db).import_employees(rows)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _parse_employee_import_file(filename: str, content: bytes) -> list[Dict[str, Any]]:
    if filename.endswith(".csv"):
        text_content = content.decode("utf-8-sig")
        return list(csv.DictReader(io.StringIO(text_content)))

    if filename.endswith(".xlsx"):
        workbook = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
        sheet = workbook.active
        rows = list(sheet.iter_rows(values_only=True))
        if not rows:
            return []
        headers = [str(value or "").strip() for value in rows[0]]
        return [
            {headers[index]: value for index, value in enumerate(row) if index < len(headers)}
            for row in rows[1:]
            if any(value not in (None, "") for value in row)
        ]

    raise ValueError("Formato no soportado. Usa CSV o XLSX")
