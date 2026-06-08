from pydantic import BaseModel, Field
from datetime import date, datetime, time
from typing import Optional
from decimal import Decimal

class BanoBase(BaseModel):
    id_baño: int
    agencia: Optional[str] = None
    tipo_productor: Optional[str] = None
    fecha: Optional[date] = None
    hora: Optional[time] = None
    neto: Optional[Decimal] = None
    iva: Optional[Decimal] = None
    total: Optional[Decimal] = None
    forma_pago: Optional[str] = None
    id_boletero: Optional[int] = None
    usuario_nombre: Optional[str] = None
    cargado_en: Optional[datetime] = None

    class Config:
        from_attributes = True

class BanoResponse(BanoBase):
    pass
