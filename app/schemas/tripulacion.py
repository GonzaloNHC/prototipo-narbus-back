from pydantic import BaseModel
from typing import Optional

class Tripulacion(BaseModel):
    id_tripulacion: Optional[int] = None
    conductor1: str
    conductor2: Optional[str] = None
    auxiliar: Optional[str] = None
    bus: str

    class Config:
        from_attributes = True