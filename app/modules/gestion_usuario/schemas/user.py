from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional, Any
from app.modules.gestion_usuario.models.rol import Role

class UsuarioBase(BaseModel):
    nombre: str
    correo: str
    rol: Any  # Cambiamos a Any temporalmente para que el validador pueda procesar el string original
    edad: Optional[int] = None
    estado: bool = True

    @field_validator("rol", mode="before")
    @classmethod
    def validate_rol(cls, v: Any) -> Role:
        if v is None:
            return None
            
        # Mapeo flexible: Acepta IDs nuevos y nombres viejos
        rol_mapping = {
            "1": Role.ADMIN,
            "2": Role.ANALISTA_FLOTA,
            "3": Role.SERVICIO_CLIENTE,
            "Administrador": Role.ADMIN,
            "Analista de Flota": Role.ANALISTA_FLOTA,
            "Servicio al Cliente": Role.SERVICIO_CLIENTE
        }
        
        if str(v) in rol_mapping:
            return rol_mapping[str(v)]
        
        # Si ya es un objeto Role, lo devolvemos
        if isinstance(v, Role):
            return v
            
        return v

class UsuarioCreate(UsuarioBase):
    password: str

class UsuarioUpdate(BaseModel):
    nombre: Optional[str] = None
    correo: Optional[str] = None
    password: Optional[str] = None
    rol: Optional[Any] = None  # Cambiamos a Any para el validador
    edad: Optional[int] = None
    descripcion: Optional[str] = None

    @field_validator("rol", mode="before")
    @classmethod
    def validate_rol(cls, v: Any) -> Role:
        if v is None:
            return None
            
        rol_mapping = {
            "1": Role.ADMIN,
            "2": Role.ANALISTA_FLOTA,
            "3": Role.SERVICIO_CLIENTE,
            "Administrador": Role.ADMIN,
            "Analista de Flota": Role.ANALISTA_FLOTA,
            "Servicio al Cliente": Role.SERVICIO_CLIENTE
        }
        
        if str(v) in rol_mapping:
            return rol_mapping[str(v)]
            
        if isinstance(v, Role):
            return v
            
        return v

class UsuarioResponse(UsuarioBase):
    id: int
    descripcion: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)