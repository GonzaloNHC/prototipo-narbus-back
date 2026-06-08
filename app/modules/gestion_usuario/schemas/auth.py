from pydantic import BaseModel
from typing import Optional
from app.modules.gestion_usuario.models.rol import Role

# --- Esquemas para Login ---
class LoginRequest(BaseModel):
    correo: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

# --- Esquemas para Registro ---
class UserCreate(BaseModel):
    nombre: str
    correo: str  
    password: str
    rol: Role = Role.SERVICIO_CLIENTE
    edad: Optional[int] = None

class UserResponse(BaseModel):
    id: int
    nombre: str
    correo: str  
    rol: Optional[Role] = None
    descripcion: Optional[str] = None
    edad: Optional[int] = None

    class Config:
        from_attributes = True