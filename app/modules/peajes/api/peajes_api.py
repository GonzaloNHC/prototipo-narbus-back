from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional, Any, Dict
import io
import re
from app.core.deps import get_db
from app.modules.peajes.schemas.peajes_schemas import PeajeRegistro, PeajeRegistro2, Peaje, TSC, PeajeStats, RazonSocialResponse
from app.modules.peajes.repository.peajes_repository import PeajesRepository

router = APIRouter(prefix="/peajes", tags=["Peajes"])

RUTA_MAIPO_FILENAME_RE = re.compile(r"^transitos?_\d+\.(xls|xlsx)$", re.IGNORECASE)

def _clean_column_name(value: Any, index: int) -> str:
    text_value = str(value or "").strip()
    return text_value if text_value else f"columna_{index + 1}"

def _clean_cell_value(value: Any):
    try:
        import pandas as pd
        if pd.isna(value):
            return None
    except Exception:
        pass
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value

def _parse_ruta_maipo_excel(content: bytes, filename: str) -> List[Dict[str, Any]]:
    try:
        import pandas as pd
    except ImportError as exc:
        raise HTTPException(status_code=500, detail=f"Pandas no esta disponible para leer el archivo: {exc}")

    frames = []
    parse_errors = []

    try:
        html_tables = pd.read_html(io.BytesIO(content))
        frames.extend(html_tables)
    except Exception as exc:
        parse_errors.append(f"HTML: {exc}")

    if not frames:
        try:
            excel_sheets = pd.read_excel(io.BytesIO(content), sheet_name=None)
            frames.extend(excel_sheets.values())
        except Exception as exc:
            try:
                excel_sheets = pd.read_excel(io.BytesIO(content), sheet_name=None, engine="xlrd")
                frames.extend(excel_sheets.values())
            except Exception as exc2:
                try:
                    excel_sheets = pd.read_excel(io.BytesIO(content), sheet_name=None, engine="openpyxl")
                    frames.extend(excel_sheets.values())
                except Exception as exc3:
                    parse_errors.append(f"Excel Default: {exc} | Excel xlrd: {exc2} | Excel openpyxl: {exc3}")

    if not frames:
        raise HTTPException(
            status_code=400,
            detail="No se pudo leer el archivo. Intenta exportarlo como Excel moderno o HTML. Detalles de error: " + " | ".join(parse_errors)
        )

    rows = []
    for frame in frames:
        df = frame.dropna(how="all").dropna(axis=1, how="all")
        if df.empty:
            continue

        df.columns = [_clean_column_name(col, idx) for idx, col in enumerate(df.columns)]
        for record in df.to_dict(orient="records"):
            cleaned = {str(key): _clean_cell_value(value) for key, value in record.items()}
            if any(value is not None and str(value).strip() != "" for value in cleaned.values()):
                rows.append(cleaned)

    if not rows:
        raise HTTPException(status_code=400, detail="El archivo no contiene filas con datos para importar.")

    return rows

@router.get("/", response_model=List[Peaje])
def get_peajes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return PeajesRepository.get_peajes(db, skip=skip, limit=limit)

@router.get("/registros", response_model=List[PeajeRegistro])
def get_peajes_registros(
    anio: Optional[int] = None,
    mes: Optional[int] = None,
    empresa_id: Optional[int] = None,
    concesionaria: Optional[str] = None,
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    return PeajesRepository.get_registros(
        db, anio=anio, mes=mes, empresa_id=empresa_id, concesionaria=concesionaria, skip=skip, limit=limit
    )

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
    concesionaria: Optional[str] = None,
    db: Session = Depends(get_db)
):
<<<<<<< HEAD
    return PeajesRepository.get_stats(db, anio=anio, mes=mes, empresa_id=empresa_id, concesionaria=concesionaria)

@router.post("/upload-tag")
def upload_tag_peajes(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        content = file.file.read()
        result = PeajesRepository.upload_peajes_raw(db, content, file.filename)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
=======
    return PeajesRepository.get_stats(db, anio=anio, mes=mes, empresa_id=empresa_id)
@router.post("/ruta-maipo/upload")
async def upload_ruta_maipo_transitos(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    filename = file.filename or ""
    if not filename.lower().endswith((".xls", ".xlsx")):
        raise HTTPException(
            status_code=400,
            detail="El archivo debe ser un Excel (.xls o .xlsx)"
        )

    content = await file.read()
    rows = _parse_ruta_maipo_excel(content, filename)
    inserted = PeajesRepository.insert_ruta_maipo_transitos(db, filename, rows)

    origen = "RutaSur" if "transitos_" in filename.lower() else "Ruta del Maipo"

    return {
        "status": "success",
        "archivo": filename,
        "origen": origen,
        "filas_insertadas": inserted
    }
>>>>>>> eab3fde2d02be5080ab97d90224c73a775a317bd
