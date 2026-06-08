# -*- coding: utf-8 -*-
from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional

class EncuestaBase(BaseModel):
    id_pasaje: str = Field(..., description="ID/Número de Pasaje único del boleto")
    
    # I. Preguntas sobre hábitos y origen
    origen_viaje: Optional[str] = Field(None, description="Origen de viaje: TEMUCO_A_LAS_CONDES, etc.")
    historial_pasajero: Optional[str] = Field(None, description="PRIMER_VIAJE o VIAJERO_FRECUENTE")
    experiencia_comentario: Optional[str] = Field(None, description="Comentario sobre la experiencia")
    
    transporte_anterior: Optional[str] = Field(None, description="OTRA_EMPRESA o OTRO_TERMINAL")
    transporte_anterior_comentario: Optional[str] = Field(None, description="Comentario sobre transporte anterior")
    
    # II. Evaluación de Horarios
    evaluacion_horario_salida: Optional[str] = Field(None, description="ME_ACOMODA_TOTALMENTE, ME_RESULTA_INDIFERENTE o NO_ME_ACOMODA")
    sugerencia_horario_salida: Optional[str] = Field(None, description="Sugerencia de horario de salida")
    
    evaluacion_horario_llegada: Optional[str] = Field(None, description="ME_ACOMODA_TOTALMENTE, ME_RESULTA_INDIFERENTE o NO_ME_ACOMODA")
    sugerencia_horario_llegada: Optional[str] = Field(None, description="Sugerencia de horario de llegada")
    
    # III. Calificaciones de la Experiencia a Bordo (1 al 5)
    calificacion_limpieza: Optional[float] = Field(None, ge=0.5, le=5.0, description="Calificación de limpieza (1-5)")
    calificacion_climatizacion: Optional[float] = Field(None, ge=0.5, le=5.0, description="Calificación de climatización (1-5)")
    calificacion_conduccion: Optional[float] = Field(None, ge=0.5, le=5.0, description="Calificación de conducción (1-5)")
    calificacion_atencion: Optional[float] = Field(None, ge=0.5, le=5.0, description="Calificación de atención tripulación (1-5)")
    calificacion_calidad_general: Optional[float] = Field(None, ge=0.5, le=5.0, description="Calificación de calidad general (1-5)")

    # Datos estáticos del servicio
    bus: Optional[str] = Field(None, description="Número de máquina / Bus")
    conductor1: Optional[str] = Field(None, description="Nombre del Chofer 1")
    conductor2: Optional[str] = Field(None, description="Nombre del Chofer 2")
    auxiliar: Optional[str] = Field(None, description="Nombre del Asistente")

    # Datos estáticos del pasajero
    nombre_pasajero: Optional[str] = Field(None, description="Nombre del Pasajero")
    telefono_pasajero: Optional[str] = Field(None, description="Teléfono del Pasajero")

    # Estado de la llamada y agendamiento
    estado: Optional[str] = Field("COMPLETADA", description="Estado de la llamada: COMPLETADA, NO_CONTESTA, RELLAMAR")
    fecha_rellamada: Optional[datetime] = Field(None, description="Fecha y hora de agendamiento para rellamar")

class EncuestaCreate(EncuestaBase):
    pass

class EncuestaUpdate(BaseModel):
    # I. Preguntas sobre hábitos y origen
    origen_viaje: Optional[str] = Field(None, description="Origen de viaje")
    historial_pasajero: Optional[str] = Field(None, description="PRIMER_VIAJE o VIAJERO_FRECUENTE")
    experiencia_comentario: Optional[str] = Field(None, description="Comentario sobre la experiencia")
    
    transporte_anterior: Optional[str] = Field(None, description="OTRA_EMPRESA o OTRO_TERMINAL")
    transporte_anterior_comentario: Optional[str] = Field(None, description="Comentario sobre transporte anterior")
    
    # II. Evaluación de Horarios
    evaluacion_horario_salida: Optional[str] = Field(None, description="Evaluación del horario de salida")
    sugerencia_horario_salida: Optional[str] = Field(None, description="Sugerencia de horario de salida")
    
    evaluacion_horario_llegada: Optional[str] = Field(None, description="Evaluación del horario de llegada")
    sugerencia_horario_llegada: Optional[str] = Field(None, description="Sugerencia de horario de llegada")
    
    # III. Calificaciones de la Experiencia a Bordo (1 al 5)
    calificacion_limpieza: Optional[float] = Field(None, ge=0.5, le=5.0, description="Calificación de limpieza (1-5)")
    calificacion_climatizacion: Optional[float] = Field(None, ge=0.5, le=5.0, description="Calificación de climatización (1-5)")
    calificacion_conduccion: Optional[float] = Field(None, ge=0.5, le=5.0, description="Calificación de conducción (1-5)")
    calificacion_atencion: Optional[float] = Field(None, ge=0.5, le=5.0, description="Calificación de atención tripulación (1-5)")
    calificacion_calidad_general: Optional[float] = Field(None, ge=0.5, le=5.0, description="Calificación de calidad general (1-5)")

    # Datos estáticos del servicio
    bus: Optional[str] = Field(None, description="Número de máquina / Bus")
    conductor1: Optional[str] = Field(None, description="Nombre del Chofer 1")
    conductor2: Optional[str] = Field(None, description="Nombre del Chofer 2")
    auxiliar: Optional[str] = Field(None, description="Nombre del Asistente")

    # Datos estáticos del pasajero
    nombre_pasajero: Optional[str] = Field(None, description="Nombre del Pasajero")
    telefono_pasajero: Optional[str] = Field(None, description="Teléfono del Pasajero")

    # Estado de la llamada y agendamiento
    estado: Optional[str] = Field(None, description="Estado de la llamada: COMPLETADA, NO_CONTESTA, NO_DESEA, RELLAMAR")
    fecha_rellamada: Optional[datetime] = Field(None, description="Fecha y hora de agendamiento para rellamar")

class EncuestaRead(EncuestaBase):
    id: int
    creado_en: datetime

    model_config = ConfigDict(from_attributes=True)
