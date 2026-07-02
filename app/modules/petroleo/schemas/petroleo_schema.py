from pydantic import BaseModel
from datetime import date
from typing import List, Optional, Any, Union

from datetime import datetime

class ViajeDetalladoEntry(BaseModel):
    id_viaje: Optional[int] = None
    fecha_hora_salida: Optional[datetime] = None
    ruta: Optional[str] = None
    empresa_ruta: Optional[str] = None
    clasificacion: Optional[str] = None
    distancia_ruta: Optional[float] = 0.0
    conductor1: Optional[str] = None
    conductor2: Optional[str] = None
    auxiliar1: Optional[str] = None

    class Config:
        from_attributes = True

class PetroleoEntry(BaseModel):
    id_carga: int
    bus_id: Optional[int] = None
    n_bus: Optional[str] = None
    patente: Optional[str] = None
    fecha_hora_carga: Optional[datetime] = None
    litros_cargados: Optional[float] = 0.0
    km_recorridos: Optional[float] = 0.0
    odometro: Optional[float] = 0.0
    total_precio: Optional[float] = 0.0
    rutas_realizadas: Optional[str] = None
    total_viajes_periodo: Optional[int] = 0
    empresa_ruta: Optional[str] = None
    clasificacion_ruta: Optional[str] = None
    es_estanque_lleno: Optional[str] = None
    region_donde_cargo: Optional[str] = None
    rendimiento_real: Union[float, str, None] = 0.0
    rendimiento_ideal: Union[float, str, None] = 0.0
    rendimiento: Union[float, str, None] = 0.0
    viajes: List[ViajeDetalladoEntry] = []

    class Config:
        from_attributes = True

class PetroleoViajeFlattened(BaseModel):
    id_viaje: Optional[int] = None
    id_carga: int
    bus_id: Optional[int] = None
    n_bus: Optional[str] = None
    patente: Optional[str] = None
    fecha_hora_salida: Optional[datetime] = None
    ruta: Optional[str] = None
    empresa_ruta: Optional[str] = None
    clasificacion: Optional[str] = None
    distancia_ruta: Optional[float] = 0.0
    conductor1: Optional[str] = None
    conductor2: Optional[str] = None
    auxiliar1: Optional[str] = None
    # Datos de la carga asociada
    fecha_hora_carga: Optional[datetime] = None
    rendimiento_real: Union[float, str, None] = 0.0
    rendimiento_ideal: Union[float, str, None] = 0.0
    rendimiento: Union[float, str, None] = 0.0
    litros_cargados_bloque: Optional[float] = 0.0
    km_recorridos_bloque: Optional[float] = 0.0

    class Config:
        from_attributes = True

class BusReport(BaseModel):
    bus_id: Optional[int] = None
    n_bus: Optional[str] = None
    patente: Optional[str] = None
    total_litros: Optional[float] = 0.0
    total_km: Optional[float] = 0.0
    rendimiento_promedio: Optional[float] = 0.0
    gasto_total_acumulado: Optional[float] = 0.0
    # Listado para gráficos y detalles
    detalles: List[PetroleoEntry]

class GeneralReport(BaseModel):
    # Ya no se usan agregados generales por petición del usuario
    datos: List[PetroleoEntry]

class PetroleoVersusResponse(BaseModel):
    bus1: Optional[BusReport] = None
    bus2: Optional[BusReport] = None

