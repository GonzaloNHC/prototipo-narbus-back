from .cliente import Cliente
from .viaje import Viaje
from .tripulacion import Tripulacion
from .calificacion import Calificacion
from .reclamo import Reclamo
from pydantic import BaseModel

class DetalleBoletoResponse(BaseModel):
    numero_boleto: str
    cliente: Cliente
    viaje: Viaje
    tripulacion: Tripulacion
    calificacion: Calificacion
    reclamo: Reclamo

    class Config:
        from_attributes = True