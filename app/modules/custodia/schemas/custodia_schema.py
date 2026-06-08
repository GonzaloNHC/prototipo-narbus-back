from pydantic import BaseModel
from datetime import date, datetime, time
from typing import Optional
from decimal import Decimal

class CustodiaBase(BaseModel):
    id_custodia_cab: int
    usuario: Optional[int] = None
    agencia: Optional[str] = None
    tipo_productor: Optional[str] = None
    fecha: Optional[date] = None
    hora: Optional[time] = None
    neto: Optional[Decimal] = None
    iva: Optional[Decimal] = None
    total: Optional[Decimal] = None
    cantidad: Optional[int] = None
    forma_pago: Optional[str] = None
    cargado_en: Optional[datetime] = None
    usuario_nombre: Optional[str] = None

    class Config:
        from_attributes = True

class CustodiaResponse(CustodiaBase):
    pass
