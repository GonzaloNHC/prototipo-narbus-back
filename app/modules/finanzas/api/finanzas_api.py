from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import date
from app.core.database import SessionLocal
from app.core.deps import get_db
from app.modules.finanzas.schemas.finanzas_schemas import (
    CajaResponse, FondoRendirResponse, BancoResponse, EmpresaResponse,
    CajaUpdate, FondoRendirUpdate, BancoUpdate, GastoResponse, OtrosResponse, OtrosUpdate
)
from app.modules.finanzas.repository.finanzas_repository import FinanzasRepository
from app.modules.finanzas.services.excel_parser import FinanzasExcelParser
from app.core.deps import get_current_user

router = APIRouter(prefix="/finanzas", tags=["Finanzas"])

@router.get("/empresas", response_model=List[EmpresaResponse])
def get_empresas(db: Session = Depends(get_db)):
    repo = FinanzasRepository(db)
    return repo.get_empresas()

@router.get("/caja", response_model=List[CajaResponse])
def get_caja(empresa_id: Optional[int] = None, db: Session = Depends(get_db)):
    repo = FinanzasRepository(db)
    return repo.get_caja_registros(empresa_id)

@router.patch("/caja/{caja_id}", response_model=CajaResponse)
def update_caja(caja_id: int, update_data: CajaUpdate, db: Session = Depends(get_db)):
    repo = FinanzasRepository(db)
    updated_caja = repo.update_caja(caja_id, update_data.model_dump(exclude_unset=True))
    if not updated_caja:
        raise HTTPException(status_code=404, detail="Registro de caja no encontrado")
    return updated_caja

@router.get("/fondo-rendir", response_model=List[FondoRendirResponse])
def get_fondo_rendir(empresa_id: Optional[int] = None, db: Session = Depends(get_db)):
    repo = FinanzasRepository(db)
    return repo.get_fondo_registros(empresa_id)

@router.patch("/fondo-rendir/{fondo_id}", response_model=FondoRendirResponse)
def update_fondo_rendir(fondo_id: int, update_data: FondoRendirUpdate, db: Session = Depends(get_db)):
    repo = FinanzasRepository(db)
    updated_fondo = repo.update_fondo(fondo_id, update_data.model_dump(exclude_unset=True))
    if not updated_fondo:
        raise HTTPException(status_code=404, detail="Registro de fondo no encontrado")
    return updated_fondo

@router.get("/bancos", response_model=List[BancoResponse])
def get_bancos(empresa_id: Optional[int] = None, db: Session = Depends(get_db)):
    repo = FinanzasRepository(db)
    return repo.get_bancos_registros(empresa_id)

@router.patch("/bancos/{banco_id}", response_model=BancoResponse)
def update_bancos(banco_id: int, update_data: BancoUpdate, db: Session = Depends(get_db)):
    repo = FinanzasRepository(db)
    updated_banco = repo.update_banco(banco_id, update_data.model_dump(exclude_unset=True))
    if not updated_banco:
        raise HTTPException(status_code=404, detail="Registro de banco no encontrado")
    return updated_banco

@router.get("/gastos", response_model=List[GastoResponse])
def get_gastos(
    empresa_id: Optional[int] = None,
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    repo = FinanzasRepository(db)
    return repo.get_gastos(empresa_id, fecha_inicio=fecha_inicio, fecha_fin=fecha_fin)

@router.get("/sibus-gastos-ingresos", response_model=List[Dict[str, Any]])
def get_sibus_gastos_ingresos(
    empresa_id: Optional[int] = None,
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    tipo: Optional[str] = None,
    solo_gastos: bool = False,
    limit: Optional[int] = Query(None, ge=1),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    repo = FinanzasRepository(db)
    return repo.get_sibus_gastos_ingresos(
        empresa_id=empresa_id,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        tipo=tipo,
        solo_gastos=solo_gastos,
        limit=limit,
        offset=offset,
    )

@router.get("/gastos-sibus", response_model=List[Dict[str, Any]])
def get_gastos_sibus(
    empresa_id: Optional[int] = None,
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    limit: Optional[int] = Query(None, ge=1),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    repo = FinanzasRepository(db)
    return repo.get_sibus_gastos_ingresos(
        empresa_id=empresa_id,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        solo_gastos=True,
        limit=limit,
        offset=offset,
    )

@router.get("/otros", response_model=List[OtrosResponse])
def get_otros(empresa_id: Optional[int] = None, db: Session = Depends(get_db)):
    repo = FinanzasRepository(db)
    return repo.get_otros_registros(empresa_id)

@router.patch("/otros/{otros_id}", response_model=OtrosResponse)
def update_otros(otros_id: int, update_data: OtrosUpdate, db: Session = Depends(get_db)):
    repo = FinanzasRepository(db)
    updated_otros = repo.update_otros(otros_id, update_data.model_dump(exclude_unset=True))
    if not updated_otros:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    return updated_otros

@router.post("/import-excel")
async def import_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user) # Opcional: restringir a admin
):
    """
    Recibe un archivo Excel/HTML de Defontana y procesa todos los movimientos.
    """
    try:
        content = await file.read()
        parser = FinanzasExcelParser()
        # El parser procesará todas las hojas y detectará módulos
        movimientos = parser.parse(content, file.filename)
        
        if not movimientos:
            raise HTTPException(status_code=400, detail="No se encontraron movimientos válidos en el archivo.")
            
        repo = FinanzasRepository(db)
        # Filtra duplicados por registro y retorna la cantidad de registros nuevos insertados
        nuevos_insertados = repo.insert_movimientos_raw(movimientos)
        
        if nuevos_insertados == 0:
            return {
                "status": "success",
                "message": f"Se procesaron {len(movimientos)} movimientos, pero todos ya existían en la base de datos.",
                "count": 0
            }

        return {
            "status": "success",
            "message": f"Se han importado {nuevos_insertados} movimientos nuevos correctamente (de un total de {len(movimientos)} en el archivo).",
            "count": nuevos_insertados
        }
    except Exception as e:
        print(f"Error en importación: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error procesando el archivo: {str(e)}")

@router.get("/cajas-raw", response_model=List[Dict[str, Any]])
def get_raw_cajas(
    fecha_inicio: date,
    fecha_fin: date,
    db: Session = Depends(get_db)
):
    """
    Obtiene los registros de la tabla raw.cajas dentro de un rango de fechas.
    """
    repo = FinanzasRepository(db)
    return repo.get_raw_cajas(fecha_inicio, fecha_fin)
