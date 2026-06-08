from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Literal

class SernacEvidenciaBase(BaseModel):
    nombre_archivo: str
    file_url: str
    tipo_archivo: Optional[str] = None

class SernacEvidenciaCreate(SernacEvidenciaBase):
    id_reclamo: int

class SernacEvidencia(SernacEvidenciaBase):
    id: int
    id_reclamo: Optional[int] = None
    fecha_subida: Optional[datetime] = None

    class Config:
        from_attributes = True

class SernacRespuestaEvidenciaBase(BaseModel):
    nombre_archivo: str
    file_url: str
    tipo_archivo: Optional[str] = None

class SernacRespuestaEvidenciaCreate(SernacRespuestaEvidenciaBase):
    id_reclamo: int

class SernacRespuestaEvidencia(SernacRespuestaEvidenciaBase):
    id: int
    id_reclamo: Optional[int] = None
    fecha_subida: Optional[datetime] = None

    class Config:
        from_attributes = True

class SernacReclamoBase(BaseModel):
    numero_caso: Optional[str] = None
    fecha_ingreso: Optional[datetime] = None
    consumidor_nombre: Optional[str] = None
    consumidor_apellido: Optional[str] = None
    consumidor_rut: Optional[str] = None
    consumidor_direccion: Optional[str] = None
    consumidor_comuna: Optional[str] = None
    consumidor_region: Optional[str] = None
    consumidor_telefono: Optional[str] = None
    consumidor_celular: Optional[str] = None
    consumidor_email: Optional[str] = None
    fecha_hecho: Optional[datetime] = None
    boleta_contrato: Optional[str] = None
    medio_pago: Optional[str] = None
    tramo_precio: Optional[str] = None
    tramo_monto_adicional: Optional[str] = None
    se_comunico_con_empresa: Optional[str] = None
    respuesta_empresa: Optional[str] = None
    explicacion_hechos: Optional[str] = None
    solucion_solicitada_1: Optional[str] = None
    solucion_solicitada_2: Optional[str] = None
    pdf_url: Optional[str] = None
    clasificacion: Optional[str] = "No asignado"
    id_pasaje: Optional[str] = None
    resolucion: Optional[str] = None

class SernacReclamoCreate(SernacReclamoBase):
    pass

class SernacReclamoUpdate(SernacReclamoBase):
    pass

class SernacReclamo(SernacReclamoBase):
    id: int
    fecha_creacion: Optional[datetime] = None
    conductor1: Optional[str] = None
    conductor2: Optional[str] = None
    auxiliar: Optional[str] = None
    bus: Optional[str] = None
    ruta: Optional[str] = None
    evidencias: List[SernacEvidencia] = []
    evidencias_respuesta: List[SernacRespuestaEvidencia] = []

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
