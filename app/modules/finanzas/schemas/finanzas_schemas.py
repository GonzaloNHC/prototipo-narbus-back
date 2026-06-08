from pydantic import BaseModel, ConfigDict
from datetime import date, datetime
from typing import Optional
from decimal import Decimal

class EmpresaBase(BaseModel):
    nombre: str
    rut: str

class EmpresaCreate(EmpresaBase):
    pass

class EmpresaResponse(EmpresaBase):
    id: int
    fecha_creacion: datetime
    model_config = ConfigDict(from_attributes=True)

class RegistroFinancieroBase(BaseModel):
    empresa_id: int
    fecha: Optional[date] = None
    numero: Optional[str] = None
    tipo: Optional[str] = None
    descripcion: Optional[str] = None
    comentario: Optional[str] = None
    debito: Decimal = Decimal("0.00")
    credito: Decimal = Decimal("0.00")
    deudor: Decimal = Decimal("0.00")
    acreedor: Decimal = Decimal("0.00")

class CajaResponse(RegistroFinancieroBase):
    id: int
    fecha_importacion: datetime
    empresa: Optional[EmpresaResponse] = None
    model_config = ConfigDict(from_attributes=True)

class CajaUpdate(BaseModel):
    tipo: Optional[str] = None
    debito: Optional[Decimal] = None
    credito: Optional[Decimal] = None
    deudor: Optional[Decimal] = None
    acreedor: Optional[Decimal] = None

class FondoRendirUpdate(BaseModel):
    tipo: Optional[str] = None
    debito: Optional[Decimal] = None
    credito: Optional[Decimal] = None
    deudor: Optional[Decimal] = None
    acreedor: Optional[Decimal] = None

class BancoUpdate(BaseModel):
    tipo: Optional[str] = None
    debito: Optional[Decimal] = None
    credito: Optional[Decimal] = None
    deudor: Optional[Decimal] = None
    acreedor: Optional[Decimal] = None

class FondoRendirResponse(RegistroFinancieroBase):
    id: int
    fecha_importacion: datetime
    empresa: Optional[EmpresaResponse] = None
    model_config = ConfigDict(from_attributes=True)

class BancoResponse(RegistroFinancieroBase):
    id: int
    cuenta_contable: str
    fecha_importacion: datetime
    empresa: Optional[EmpresaResponse] = None
    model_config = ConfigDict(from_attributes=True)

class OtrosUpdate(BaseModel):
    tipo: Optional[str] = None
    debito: Optional[Decimal] = None
    credito: Optional[Decimal] = None
    deudor: Optional[Decimal] = None
    acreedor: Optional[Decimal] = None

class OtrosResponse(RegistroFinancieroBase):
    id: int
    cuenta_contable: str
    fecha_importacion: datetime
    empresa: Optional[EmpresaResponse] = None
    model_config = ConfigDict(from_attributes=True)

class GastoResponse(RegistroFinancieroBase):
    id: int
    cuenta_contable: str
    fecha_importacion: datetime
    empresa: Optional[EmpresaResponse] = None
    model_config = ConfigDict(from_attributes=True)

