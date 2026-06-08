from pydantic import BaseModel
from typing import Optional

class Calificacion(BaseModel):
    id_calificacion: Optional[int] = None
    puntualidad: Optional[int] = None 
    servicio: Optional[int] = None
    calidad: Optional[int] = None
    limpieza: Optional[int] = None
    total_puntuacion: Optional[float] = 0.0
    opinion: Optional[str] = None

    class Config:
        from_attributes = True