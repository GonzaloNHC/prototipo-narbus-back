from pydantic import BaseModel, ConfigDict
from datetime import date, time
from typing import List, Optional, Union

class ViajeBase(BaseModel):
    fecha_salida: date
    hora_salida: Union[time, str]
    dia_semana: Optional[str] = None
    nombre: Optional[str] = None
    clasificacion: Optional[str] = None
    origen: Optional[str] = None
    destino: Optional[str] = None
    trayecto: Optional[str] = None
    boletos: Optional[Union[int, str]] = 0
    bol_ruta: Optional[Union[int, str]] = 0
    venta: Optional[Union[float, str]] = 0.0
    ven_ruta: Optional[Union[float, str]] = 0.0
    cant_asientos: Optional[Union[int, str]] = 0
    n_bus: Optional[str] = None
    ocupacion_decimal: Optional[Union[float, str]] = 0.0
    ocupacion: Optional[str] = None
    nombre_conductor: Optional[str] = None
    apellido_conductor: Optional[str] = None

class ViajeRead(ViajeBase):
    class Config:
        from_attributes = True

class ViajeSummary(BaseModel):
    total_boletos: int
    total_venta_boleteria: float
    total_venta_ruta: float
    total_venta_general: float
    ocupacion_promedio_dia: float
    cantidad_viajes: int

class SalesDistribution(BaseModel):
    trayecto: Optional[str] = "Sin Trayecto"
    venta_boleteria: float
    venta_ruta: float
    boletos_boleteria: int
    boletos_ruta: int
    porcentaje_venta_ruta: float

class RoutePerformance(BaseModel):
    trayecto: Optional[str] = "Sin Trayecto"
    ocupacion_promedio: float
    ventas_totales: float
    boletos_totales: int
    boletos_oficina: int
    boletos_ruta: int
    cantidad_viajes: int

class ClassificationPerformance(BaseModel):
    clasificacion: Optional[str] = "Sin Clasificación"
    ocupacion_promedio: float
    venta_boleteria: float
    venta_ruta: float
    boletos_totales: int
    cantidad_viajes: int

class DailyPerformance(BaseModel):
    dia_semana: str
    venta_boleteria_avg: float
    venta_ruta_avg: float
    ocupacion_avg: float
    cantidad_viajes: int

class PasajeContacto(BaseModel):
    numero_boleto: str
    nombre_pasajero: Optional[str] = None
    email: Optional[str] = None
    telefono: Optional[str] = None
    asiento: Optional[str] = None
    id_servicio: Optional[str] = None
    ruta: Optional[str] = None
    origen: Optional[str] = None
    destino: Optional[str] = None
    fecha_salida: Optional[date] = None
    hora_salida: Optional[str] = None

class PasajesContactosResponse(BaseModel):
    total: int
    boletos: List[PasajeContacto]

class DynamicCatalogs(BaseModel):
    dias_semana: List[str]
    clasificaciones: List[str]
    trayectos: List[str]
    buses: List[str]
    conductores: List[str]
    horas_salida: List[str]
    rutas: List[str]

class ViajesDashboardFull(BaseModel):
    viajes: List[ViajeRead]
    total_viajes: int
    stats: ViajeSummary
    route_analytics: List[RoutePerformance]
    classification_analytics: List[ClassificationPerformance]
    sales_distribution: List[SalesDistribution]
    low_occupancy: List[ViajeRead]
    catalogs: DynamicCatalogs
    daily_performance: List[DailyPerformance]

class ViajesListResponse(BaseModel):
    total: int
    page: int
    limit: int
    data: List[ViajeRead]
