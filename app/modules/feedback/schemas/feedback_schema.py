from pydantic import BaseModel, ConfigDict
from datetime import date, time
from typing import List, Optional, Union


class FeedbackBase(BaseModel):
    pasajes: Optional[Union[int, str]] = None
    puntualidad: Optional[float] = None
    servicio: Optional[float] = None
    calidad: Optional[float] = None
    limpieza: Optional[float] = None
    total_punt_web: Optional[Union[float, str]] = None
    opinion: Optional[str] = None
    origen: Optional[str] = None
    origen_web: Optional[str] = None
    destino: Optional[str] = None
    ruta: Optional[str] = None
    fecha_salida: Optional[date] = None
    hora_salida: Optional[Union[time, str]] = None
    nombre_cliente: Optional[str] = None
    telefono: Optional[str] = None
    conductor1: Optional[str] = None
    conductor2: Optional[str] = None
    auxiliar: Optional[str] = None
    bus: Optional[str] = None
    observaciones: Optional[str] = None
    contactado: Optional[Union[bool, str]] = False
    clasificacion: Optional[str] = None
    clasificacion_gestion: Optional[str] = None
    fecha_evaluacion: Optional[date] = None
    re_evaluada: Optional[bool] = False
    reevaluacion_solicitada: Optional[bool] = False


class FeedbackRead(FeedbackBase):
    model_config = ConfigDict(from_attributes=True)


class FeedbackKPISummary(BaseModel):
    promedio_puntualidad: float
    promedio_servicio: float
    promedio_calidad: float
    promedio_limpieza: float
    promedio_total: float
    cantidad_total: int
    cantidad_contactados: int
    porcentaje_contactados: float


class FeedbackMetric(BaseModel):
    label: str
    promedio: float
    cantidad: int


class FeedbackDashboard(BaseModel):
    feedbacks: Optional[List[FeedbackRead]] = None
    summary: FeedbackKPISummary
    by_route: List[FeedbackMetric]
    by_conductor: List[FeedbackMetric]
    by_time: List[FeedbackMetric]
    by_time_general: List[FeedbackMetric]
    by_week_recent: List[FeedbackMetric]
    by_source: List[FeedbackMetric]
    by_category: List[FeedbackMetric]
    total: int


class FeedbackListResponse(BaseModel):
    total: int
    page: int
    limit: Optional[int] = None
    data: List[FeedbackRead]


class FeedbackUpdate(BaseModel):
    contactado: Optional[bool] = None
    observaciones: Optional[str] = None
    clasificacion_gestion: Optional[str] = None
    reevaluacion_solicitada: Optional[bool] = None


class TicketData(BaseModel):
    id_pasaje: Optional[str] = None
    nombre_pasajero: Optional[str] = ""
    telefono: Optional[str] = None
    asiento: Optional[str] = None
    id_servicio: Optional[str] = None
    ruta: Optional[str] = None
    origen: Optional[str] = None
    destino: Optional[str] = None
    fecha_salida: Optional[date] = None
    hora_salida: Optional[str] = None
    conductor1: Optional[str] = None
    conductor2: Optional[str] = None
    auxiliar: Optional[str] = None
    bus: Optional[str] = None
    ya_encuestado: Optional[bool] = False
    encuesta_estado: Optional[str] = None
    historial_encuestas: Optional[dict] = None
