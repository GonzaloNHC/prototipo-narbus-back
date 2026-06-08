from pydantic import BaseModel
from datetime import date
from typing import List, Optional

class PetroleoEntry(BaseModel):
    bus_id: int
    n_bus: str
    patente: str
    fecha: date
    litros_dia: Optional[float] = 0.0
    km_dia: Optional[float] = 0.0
    rendimiento_dia: Optional[float] = 0.0
    gasto_total: Optional[float] = 0.0
    rutas_dia: Optional[str] = None
    conductor1_nombre: Optional[str] = None
    conductor2_nombre: Optional[str] = None
    auxiliar1_nombre: Optional[str] = None

    class Config:
        from_attributes = True

class BusReport(BaseModel):
    bus_id: int
    n_bus: str
    patente: str
    total_litros: Optional[float] = 0.0
    total_km: Optional[float] = 0.0
    rendimiento_promedio: Optional[float] = 0.0
    gasto_total_acumulado: Optional[float] = 0.0
    # Listado diario para gráficos y detalles
    detalles: List[PetroleoEntry]

class GeneralReport(BaseModel):
    rendimiento_total: Optional[float] = 0.0
    gasto_total: Optional[float] = 0.0
    litros_consumidos_totales: Optional[float] = 0.0
    kilometro_recorrido_totales: Optional[float] = 0.0
    # Desglose por bus para la tabla general
    datos_por_bus: List[dict] 
