# -*- coding: utf-8 -*-
from sqlalchemy import Column, Integer, String, DateTime, Text, func, Float
from app.core.database import Base

class EncuestaSatisfaccionModel(Base):
    """
    Representa la tabla public.encuestas_satisfaccion de la base de datos Neon.
    Almacena las encuestas de satisfacción manuales de los pasajeros vinculadas a su id_pasaje.
    """
    __tablename__ = "encuestas_satisfaccion"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_pasaje = Column(String(50), nullable=False, index=True)
    
    # I. Preguntas sobre hábitos y origen
    origen_viaje = Column(String(100), nullable=True)
    historial_pasajero = Column(String(50), nullable=True)
    experiencia_comentario = Column(Text, nullable=True)
    
    transporte_anterior = Column(String(100), nullable=True)
    transporte_anterior_comentario = Column(Text, nullable=True)
    
    # II. Evaluación de Horarios
    evaluacion_horario_salida = Column(String(50), nullable=True)
    sugerencia_horario_salida = Column(String(255), nullable=True)
    
    evaluacion_horario_llegada = Column(String(50), nullable=True)
    sugerencia_horario_llegada = Column(String(255), nullable=True)
    
    # III. Calificaciones de la Experiencia a Bordo (1 al 5)
    calificacion_limpieza = Column(Float, nullable=True)
    calificacion_climatizacion = Column(Float, nullable=True)
    calificacion_conduccion = Column(Float, nullable=True)
    calificacion_atencion = Column(Float, nullable=True)
    calificacion_calidad_general = Column(Float, nullable=True)
    
    # Datos del servicio (Guardado estático e histórico para consistencia)
    bus = Column(String(50), nullable=True)
    conductor1 = Column(String(100), nullable=True)
    conductor2 = Column(String(100), nullable=True)
    auxiliar = Column(String(100), nullable=True)
    
    # Datos del pasajero (Para consistencia cuando en raw.pasajes viene vacío/nulo)
    nombre_pasajero = Column(String(150), nullable=True)
    telefono_pasajero = Column(String(50), nullable=True)

    # Estado de la llamada y agendamiento
    estado = Column(String(50), nullable=False, default="COMPLETADA", index=True)
    fecha_rellamada = Column(DateTime(timezone=True), nullable=True)
    
    # Auditoría
    creado_en = Column(DateTime(timezone=True), default=func.now(), nullable=False, index=True)

    def __repr__(self):
        return f"<EncuestaSatisfaccion(id={self.id}, id_pasaje='{self.id_pasaje}', creado_en='{self.creado_en}')>"
