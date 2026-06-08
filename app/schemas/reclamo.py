from pydantic import BaseModel
from typing import Optional

class Reclamo(BaseModel):
    id_reclamo: Optional[int] = None
    observaciones: Optional[str]
    contactado: bool = False

    class Config:
        from_attributes = True