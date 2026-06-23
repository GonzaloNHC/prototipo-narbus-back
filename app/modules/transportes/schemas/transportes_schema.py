from datetime import date, datetime, time
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

# --- INSTITUCION ---
class InstitucionBase(BaseModel):
    nombre: str
    rut: Optional[str] = None
    telefono: Optional[str] = None

class InstitucionCreate(InstitucionBase):
    pass

class InstitucionUpdate(BaseModel):
    nombre: Optional[str] = None
    rut: Optional[str] = None
    telefono: Optional[str] = None

class Institucion(InstitucionBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# --- VIAJE ESPECIAL ---
class ViajeEspecialBase(BaseModel):
    numero: int
    valor: int = 0
    institucion: str
    servicio: str
    fecha_salida: date
    hora_salida: Optional[str] = None
    fecha_regreso: Optional[date] = None
    hora_regreso: Optional[str] = None
    detalles: Optional[str] = None
    estado_pago: Optional[str] = "pendiente"
    factura: Optional[str] = None
    sin_factura: Optional[bool] = False
    fecha_pago: Optional[date] = None
    forma_pago: Optional[str] = None
    monto_pagado: Optional[int] = 0

class ViajeEspecialCreate(ViajeEspecialBase):
    pass

class ViajeEspecialUpdate(BaseModel):
    numero: Optional[int] = None
    valor: Optional[int] = None
    institucion: Optional[str] = None
    servicio: Optional[str] = None
    fecha_salida: Optional[date] = None
    hora_salida: Optional[str] = None
    fecha_regreso: Optional[date] = None
    hora_regreso: Optional[str] = None
    detalles: Optional[str] = None
    estado_pago: Optional[str] = None
    factura: Optional[str] = None
    sin_factura: Optional[bool] = None
    fecha_pago: Optional[date] = None
    forma_pago: Optional[str] = None
    monto_pagado: Optional[int] = None

class ViajeEspecial(ViajeEspecialBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# --- COTIZACION ---
class CotizacionBase(BaseModel):
    numero: str
    cliente_nombre: Optional[str] = None
    cliente_rut: Optional[str] = None
    cliente_direccion: Optional[str] = None
    cliente_correo: Optional[str] = None
    detalle: Optional[str] = None
    cantidad: Optional[int] = 1
    fecha_salida: Optional[date] = None
    fecha_regreso: Optional[date] = None
    valor_unitario: Optional[int] = None
    valor_total: Optional[int] = None

class CotizacionCreate(CotizacionBase):
    pass

class CotizacionUpdate(BaseModel):
    numero: Optional[str] = None
    cliente_nombre: Optional[str] = None
    cliente_rut: Optional[str] = None
    cliente_direccion: Optional[str] = None
    cliente_correo: Optional[str] = None
    detalle: Optional[str] = None
    cantidad: Optional[int] = None
    fecha_salida: Optional[date] = None
    fecha_regreso: Optional[date] = None
    valor_unitario: Optional[int] = None
    valor_total: Optional[int] = None

class Cotizacion(CotizacionBase):
    id: int
    created_at: Optional[datetime] = None
    created_by: Optional[int] = None

    class Config:
        from_attributes = True

# --- HISTORIAL PAGO ---
class HistorialPagoBase(BaseModel):
    viaje_id: int
    monto: int
    fecha: date
    forma_pago: Optional[str] = None
    comprobante: Optional[str] = None  # Base64 string or url

class HistorialPagoCreate(HistorialPagoBase):
    pass

class HistorialPago(HistorialPagoBase):
    id: int
    usuario_id: Optional[int] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# --- DASHBOARD STATS ---
class DashboardStats(BaseModel):
    total_ventas: int = 0
    total_recaudado: int = 0
    saldo_pendiente: int = 0
    total_viajes: int = 0

class DashboardRow(BaseModel):
    id: int
    numero: int
    fecha_salida: date
    institucion: str
    servicio: str
    valor: int
    monto_pagado: int
    saldo: int
    estado_pago: str
    factura: Optional[str] = None
    sin_factura: bool = False

class DashboardResponse(BaseModel):
    stats: DashboardStats
    viajes: List[DashboardRow]

# --- REPORTE FINANCIERO ---
class ReporteFinanciero(BaseModel):
    total_viajes: int = 0
    total_recaudado: int = 0
    total_liberado: int = 0  # Facturado o sin factura y cobrado
    saldo_pendiente: int = 0
    viajes: List[Dict[str, Any]]
