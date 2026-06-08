from pydantic import BaseModel
# Estas importaciones buscan la CLASE exacta dentro de cada ARCHIVO
from .cliente import Cliente
from .viaje import Viaje
from .tripulacion import Tripulacion
from .calificacion import Calificacion
from .reclamo import Reclamo
from typing import Optional


class DetalleBoletoResponse(BaseModel):
    numero_boleto: str
    cliente: Optional[Cliente] = None
    viaje: Optional[Viaje] = None
    tripulacion: Optional[Tripulacion] = None
    calificacion: Optional[Calificacion] = None
    reclamo: Optional[Reclamo] = None

    class Config:
        from_attributes = True