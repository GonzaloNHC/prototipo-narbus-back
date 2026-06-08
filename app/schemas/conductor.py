from pydantic import BaseModel, Field
from typing import Optional

class ConductorBase(BaseModel):
    nombre: str = Field(..., example="Juan Carlos Poblete")

class ConductorRanking(ConductorBase):
    # Ajustado para reflejar los 4 criterios de tu tabla Calificacion
    promedio_puntualidad: float
    promedio_servicio: float
    promedio_calidad: float
    promedio_limpieza: float
    promedio_total: float  # El promedio de la columna total_puntuacion
    total_viajes: int

    class Config:
        from_attributes = True