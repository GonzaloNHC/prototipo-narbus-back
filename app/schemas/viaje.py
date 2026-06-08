from pydantic import BaseModel
from datetime import date, time  
from typing import Optional

class Viaje(BaseModel):
    id_viaje: Optional[int] = None
    origen: str
    destino: str
    ruta: Optional[str] = None
    fecha_salida: str  
    hora_salida: str   
    web_origen: Optional[str]

    class Config:
        from_attributes = True