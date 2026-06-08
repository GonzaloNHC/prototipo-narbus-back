from pydantic import BaseModel, ConfigDict
from datetime import date, datetime, timedelta
from typing import Optional, List, Any

class ScaniaBase(BaseModel):
    vehiculo: Optional[str] = None
    consumo_medio_km_l: Optional[float] = None
    distancia_km: Optional[float] = None
    tiempo_motor: Optional[Any] = None  # Interval as Any or timedelta
    aplic_freno_100: Optional[float] = None
    aplic_fuertes_freno_100: Optional[float] = None
    acel_fuerte_100: Optional[float] = None
    ralenti_pct: Optional[float] = None
    exceso_velocidad_pct: Optional[float] = None
    inercia_pct: Optional[float] = None
    driver_support_pct: Optional[float] = None
    pendientes_pct: Optional[float] = None
    anticipacion_pct: Optional[float] = None
    uso_frenos_pct: Optional[float] = None
    seleccion_marcha_pct: Optional[float] = None
    consumo_diesel_total_litros: Optional[float] = None
    consumo_diesel_ralenti_litros: Optional[float] = None
    tiempo_motor_ralenti: Optional[Any] = None
    distancia_crucero_km: Optional[float] = None
    aplic_freno_cantidad: Optional[float] = None
    aplic_fuertes_freno_cantidad: Optional[float] = None
    fecha_reporte: Optional[date] = None
    source_name: Optional[str] = None
    fecha_carga: Optional[datetime] = None

class ScaniaResponse(ScaniaBase):
    id: int
    
    model_config = ConfigDict(from_attributes=True)

class ScaniaListResponse(BaseModel):
    data: List[ScaniaResponse]
    total: int
