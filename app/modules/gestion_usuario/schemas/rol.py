from pydantic import BaseModel
from typing import Optional

class RolBase(BaseModel):
    nombre: str


class RolCreate(RolBase):
    pass


class RolResponse(RolBase):
    id_rol: int
    descripcion: Optional[str] = None  

    class Config:
        from_attributes = True