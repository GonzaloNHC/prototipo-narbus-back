from pydantic import BaseModel
from typing import Optional

class Cliente(BaseModel):
    id_cliente: Optional[int] = None
    nombre_completo: str
    telefono: Optional[str]

    class Config:
        from_attributes = True