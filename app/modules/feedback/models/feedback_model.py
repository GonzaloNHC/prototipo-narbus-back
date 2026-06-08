# -*- coding: utf-8 -*-
from sqlalchemy import Column, Integer, String, Date, Float, Boolean, BigInteger, DateTime, func
from app.core.database import Base

# IMPORTANTE: Los nombres de columna en la vista vw_reclamos_puntuaciones_detalle
# deben coincidir exactamente con los definidos en la base de datos.
_COL_OPINION = "Opinión"
_COL_TELEFONO = "Teléfono"


class FeedbackModel(Base):
    """
    Representa la vista vista_calificaciones_unificada de la base de datos Narbus.
    Esta vista unifica reclamos, puntuaciones, pasajes y servicios con mayor detalle.
    """

    __tablename__ = "vista_calificaciones_unificada"
    __table_args__ = {"schema": "public"}

    # Mapping exacto de columnas para la vista vista_calificaciones_unificada
    pasajes = Column(String, primary_key=True, name="Pasajes")

    puntualidad = Column(Float, name="puntualidad")
    servicio = Column(Float, name="Servicio")
    calidad = Column(Float, name="calidad")
    limpieza = Column(Float, name="limpieza")
    total_punt_web = Column(Float, name="Total puntuacion")
    opinion = Column(String, name="Opinión")
    origen = Column(String, name="Origen")
    destino = Column(String, name="Destino")
    ruta = Column(String, name="ruta")
    fecha_salida = Column(Date, primary_key=True, name="Fecha salida")
    hora_salida = Column(String, name="Hora salida")
    nombre_cliente = Column(String, primary_key=True, name="Nombre completo")
    telefono = Column(String, name="Teléfono")
    conductor1 = Column(String, name="conductor1")
    conductor2 = Column(String, name="conductor2")
    auxiliar = Column(String, name="auxiliar")
    bus = Column(String, name="nbus")
    observaciones = Column(String, name="Observaciones")
    contactado = Column(String, name="Contactado")
    origen_web = Column(String, name="web")
    clasificacion = Column(String, name="clasificacion")
    clasificacion_gestion = Column(String, name="clasificacion_gestion")
    fecha_evaluacion = Column(Date, name="fecha_evaluacion")
    re_evaluada = Column(Boolean, name="re_evaluada")
    reevaluacion_solicitada = Column(Boolean, name="reevaluacion_solicitada")


class FeedbackGestionModel(Base):
    """
    Representa la tabla feedback_gestion donde se guardan las acciones manuales
    de los administradores sobre un feedback.
    """
    __tablename__ = "feedback_gestion"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    pasaje_id = Column(BigInteger)
    nombre_cliente = Column(String)
    fecha_salida = Column(Date)
    web = Column(String)
    observaciones = Column(String)
    contactado = Column(String) # Almacenado como texto "true"/"false"
    clasificacion = Column(String) # Esta es la clasificacion_gestion
    re_evaluada = Column(Boolean, default=False)
    reevaluacion_solicitada = Column(Boolean, default=False)


class EvidenciaCalificacionesModel(Base):
    """
    Representa la tabla evidencia_calificaciones donde se guardan los archivos
    de evidencia asociados a las re-evaluaciones de calificaciones.
    """
    __tablename__ = "evidencia_calificaciones"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    pasaje_id = Column(String(100), nullable=False)
    archivo_nombre = Column(String(255), nullable=False)
    archivo_url = Column(String(500), nullable=False)
    fecha_subida = Column(DateTime, default=func.now())
