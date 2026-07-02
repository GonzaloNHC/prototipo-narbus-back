from pydantic import BaseModel, ConfigDict
from datetime import date, time, datetime
from typing import Optional, List
from decimal import Decimal

class PeajeBase(BaseModel):
    nombre_peaje: str
    monto_dos_ejes: Decimal
    monto_mas_de_dos_ejes: Optional[str] = None
    Concesion: Optional[str] = None
    peaje: Optional[str] = None

class Peaje(PeajeBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class TSCBase(BaseModel):
    id_tarjeta: int
    id_bus: int
    concesionaria: Optional[str] = None
    patente: Optional[str] = None
    empresa: Optional[int] = None
    comentario: Optional[str] = None

class TSC(TSCBase):
    model_config = ConfigDict(from_attributes=True)

class RazonSocialResponse(BaseModel):
    id: int
    nombre: str
    rut: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class GastoMensual(BaseModel):
    mes: int
    anio: int
    monto: float

class GastoEmpresa(BaseModel):
    empresa: str
    monto: float

class GastoPeaje(BaseModel):
    peaje: str
    monto: float

class GastoBus(BaseModel):
    n_bus: str
    monto: float

class GastoMesEmpresa(BaseModel):
    mes: int
    anio: int
    empresa: str
    monto: float

class GastoConcesionaria(BaseModel):
    concesionaria: str
    monto: float

class PeajeStats(BaseModel):
    total_gastos: float
    promedio_mensual: float
    gasto_por_mes: List[GastoMensual]
    gasto_por_empresa: List[GastoEmpresa]
    gasto_por_mes_empresa: List[GastoMesEmpresa]
    top_peajes: List[GastoPeaje]
    top_buses: List[GastoBus]
    gasto_por_concesionaria: List[GastoConcesionaria]

class PeajeRegistroBase(BaseModel):
    patente: Optional[str] = None
    fecha: date
    hora: time
    id_peaje: int
    categoria: Optional[str] = None
    n_documento: Optional[str] = None
    monto_credito: Optional[Decimal] = None
    monto_debito: Optional[Decimal] = None
    monto_total: Optional[Decimal] = None
    via: Optional[str] = None
    operacion: Optional[str] = None
    tsc: Optional[str] = None
    sentido: Optional[str] = None
    tipo_vehiculo: Optional[str] = None
    tipo_horario: Optional[str] = None
    observacion: Optional[str] = None
    punto_cobro: Optional[str] = None
    id_viaje: Optional[int] = None
    origen_raw: Optional[str] = None
    archivo: Optional[str] = None
    fecha_carga_raw: Optional[datetime] = None
    tipo_registro: Optional[str] = None

class PeajeRegistro(PeajeRegistroBase):
    id: int
    nombre_peaje: Optional[str] = None
    peaje_info: Optional[Peaje] = None
    tsc_info: Optional[TSC] = None
    model_config = ConfigDict(from_attributes=True)

class PeajeRegistro2Base(BaseModel):
    id_bus: Optional[int] = None
    fecha: Optional[date] = None
    hora: Optional[time] = None
    punto_cobro: Optional[str] = None
    categoria: Optional[str] = None
    monto: Optional[Decimal] = None
    nro_documento: Optional[str] = None
    empresa: Optional[int] = None
    id_peaje: Optional[int] = None
    id_viaje: Optional[int] = None

class PeajeRegistro2(PeajeRegistro2Base):
    id: int
    nombre_peaje: Optional[str] = None
    peaje_info: Optional[Peaje] = None
    tsc_info: Optional[TSC] = None
    model_config = ConfigDict(from_attributes=True)
