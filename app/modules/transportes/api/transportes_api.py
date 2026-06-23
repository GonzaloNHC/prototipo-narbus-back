from datetime import date
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, check_role
from app.core.legacy_mysql import get_transportes_db
from app.modules.gestion_usuario.models.rol import Role
from app.modules.transportes.repository.transportes_repository import TransportesRepository
from app.modules.transportes.schemas import transportes_schema

router = APIRouter(
    prefix="/transportes",
    tags=["Transportes Especiales"],
)

def _repo(db: Session) -> TransportesRepository:
    return TransportesRepository(db)

# ==========================================
#   DASHBOARD ENDPOINTS
# ==========================================
@router.get("/dashboard/stats", response_model=transportes_schema.DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_transportes_db)):
    return _repo(db).get_dashboard_stats()

@router.get("/dashboard/rows", response_model=List[transportes_schema.DashboardRow])
def get_dashboard_rows(
    search: Optional[str] = Query(None),
    cliente: Optional[str] = Query(None),
    db: Session = Depends(get_transportes_db)
):
    return _repo(db).get_dashboard_rows(search=search, cliente=cliente)

# ==========================================
#   VIAJES ENDPOINTS
# ==========================================
@router.get("/viajes")
def get_viajes(
    search: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_transportes_db)
):
    viajes, total = _repo(db).get_viajes(search=search, limit=limit, offset=offset)
    return {"total": total, "viajes": viajes}

@router.get("/viajes/{viaje_id}", response_model=transportes_schema.ViajeEspecial)
def get_viaje_by_id(viaje_id: int, db: Session = Depends(get_transportes_db)):
    viaje = _repo(db).get_viaje_by_id(viaje_id)
    if not viaje:
        raise HTTPException(status_code=404, detail="Viaje especial no encontrado")
    return viaje

@router.post("/viajes", response_model=transportes_schema.ViajeEspecial)
def create_viaje(
    payload: transportes_schema.ViajeEspecialCreate,
    db: Session = Depends(get_transportes_db)
):
    return _repo(db).create_viaje(payload.model_dump())

@router.put("/viajes/{viaje_id}", response_model=transportes_schema.ViajeEspecial)
def update_viaje(
    viaje_id: int,
    payload: transportes_schema.ViajeEspecialUpdate,
    db: Session = Depends(get_transportes_db)
):
    viaje = _repo(db).update_viaje(viaje_id, payload.model_dump(exclude_unset=True))
    if not viaje:
        raise HTTPException(status_code=404, detail="Viaje especial no encontrado")
    return viaje

@router.delete("/viajes/{viaje_id}")
def delete_viaje(viaje_id: int, db: Session = Depends(get_transportes_db)):
    success = _repo(db).delete_viaje(viaje_id)
    if not success:
        raise HTTPException(status_code=404, detail="Viaje especial no encontrado")
    return {"message": "Viaje especial eliminado correctamente"}

# ==========================================
#   COTIZACIONES ENDPOINTS
# ==========================================
@router.get("/cotizaciones", response_model=List[transportes_schema.Cotizacion])
def get_cotizaciones(
    search: Optional[str] = Query(None),
    db: Session = Depends(get_transportes_db)
):
    return _repo(db).get_cotizaciones(search=search)

@router.post("/cotizaciones", response_model=transportes_schema.Cotizacion)
def create_cotizacion(
    payload: transportes_schema.CotizacionCreate,
    db: Session = Depends(get_transportes_db),
    current_user: Any = Depends(get_current_user)
):
    user_id = getattr(current_user, "id", None)
    return _repo(db).create_cotizacion(payload.model_dump(), user_id=user_id)

@router.put("/cotizaciones/{cotizacion_id}", response_model=transportes_schema.Cotizacion)
def update_cotizacion(
    cotizacion_id: int,
    payload: transportes_schema.CotizacionUpdate,
    db: Session = Depends(get_transportes_db)
):
    cotizacion = _repo(db).update_cotizacion(cotizacion_id, payload.model_dump(exclude_unset=True))
    if not cotizacion:
        raise HTTPException(status_code=404, detail="Cotización no encontrada")
    return cotizacion

@router.delete("/cotizaciones/{cotizacion_id}")
def delete_cotizacion(cotizacion_id: int, db: Session = Depends(get_transportes_db)):
    success = _repo(db).delete_cotizacion(cotizacion_id)
    if not success:
        raise HTTPException(status_code=404, detail="Cotización no encontrada")
    return {"message": "Cotización eliminada correctamente"}

# ==========================================
#   INSTITUCIONES ENDPOINTS
# ==========================================
@router.get("/instituciones", response_model=List[transportes_schema.Institucion])
def get_instituciones(
    search: Optional[str] = Query(None),
    db: Session = Depends(get_transportes_db)
):
    return _repo(db).get_instituciones(search=search)

@router.post("/instituciones", response_model=transportes_schema.Institucion)
def create_institucion(
    payload: transportes_schema.InstitucionCreate,
    db: Session = Depends(get_transportes_db)
):
    return _repo(db).create_institucion(payload.model_dump())

@router.put("/instituciones/{inst_id}", response_model=transportes_schema.Institucion)
def update_institucion(
    inst_id: int,
    payload: transportes_schema.InstitucionUpdate,
    db: Session = Depends(get_transportes_db)
):
    institucion = _repo(db).update_institucion(inst_id, payload.model_dump(exclude_unset=True))
    if not institucion:
        raise HTTPException(status_code=404, detail="Institución no encontrada")
    return institucion

@router.delete("/instituciones/{inst_id}")
def delete_institucion(inst_id: int, db: Session = Depends(get_transportes_db)):
    success = _repo(db).delete_institucion(inst_id)
    if not success:
        raise HTTPException(status_code=404, detail="Institución no encontrada")
    return {"message": "Institución eliminada correctamente"}

# ==========================================
#   FACTURACION Y ABONOS
# ==========================================
@router.get("/facturacion")
def get_facturacion(
    estado: Optional[str] = Query(None),
    db: Session = Depends(get_transportes_db)
):
    return _repo(db).get_facturacion(estado=estado)

@router.get("/viajes/{viaje_id}/pagos", response_model=List[transportes_schema.HistorialPago])
def get_viaje_pagos(viaje_id: int, db: Session = Depends(get_transportes_db)):
    return _repo(db).get_pagos_by_viaje(viaje_id)

@router.post("/viajes/{viaje_id}/pagos", response_model=transportes_schema.HistorialPago)
def add_viaje_pago(
    viaje_id: int,
    payload: transportes_schema.HistorialPagoCreate,
    db: Session = Depends(get_transportes_db),
    current_user: Any = Depends(get_current_user)
):
    user_id = getattr(current_user, "id", None)
    return _repo(db).add_pago(
        viaje_id=viaje_id,
        monto=payload.monto,
        fecha=payload.fecha,
        forma_pago=payload.forma_pago,
        comprobante=payload.comprobante,
        user_id=user_id
    )

@router.delete("/pagos/{pago_id}")
def delete_pago(pago_id: int, db: Session = Depends(get_transportes_db)):
    success = _repo(db).delete_pago(pago_id)
    if not success:
        raise HTTPException(status_code=404, detail="Abono/Pago no encontrado")
    return {"message": "Abono eliminado correctamente y saldo de viaje actualizado"}

class FacturaUpdateRequest(transportes_schema.BaseModel):
    factura: Optional[str] = None
    sin_factura: bool = False

@router.put("/viajes/{viaje_id}/factura", response_model=transportes_schema.ViajeEspecial)
def update_viaje_factura(
    viaje_id: int,
    payload: FacturaUpdateRequest,
    db: Session = Depends(get_transportes_db)
):
    viaje = _repo(db).update_factura(viaje_id, payload.factura, payload.sin_factura)
    if not viaje:
        raise HTTPException(status_code=404, detail="Viaje especial no encontrado")
    return viaje

# ==========================================
#   REPORTES FINANCIEROS
# ==========================================
@router.get("/reportes", response_model=transportes_schema.ReporteFinanciero)
def get_reporte(
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    cliente: Optional[str] = Query(None),
    db: Session = Depends(get_transportes_db)
):
    return _repo(db).get_reporte(fecha_inicio=fecha_inicio, fecha_fin=fecha_fin, cliente=cliente)
