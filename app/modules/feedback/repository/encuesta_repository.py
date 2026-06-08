# -*- coding: utf-8 -*-
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.modules.feedback.models.encuesta_model import EncuestaSatisfaccionModel
from app.modules.feedback.schemas.encuesta_schema import EncuestaCreate
from typing import List, Optional

class EncuestaRepository:
    @staticmethod
    def create_encuesta(db: Session, encuesta_in: EncuestaCreate) -> EncuestaSatisfaccionModel:
        """
        Inserta una nueva encuesta en public.encuestas_satisfaccion.
        """
        db_obj = EncuestaSatisfaccionModel(
            id_pasaje=encuesta_in.id_pasaje,
            origen_viaje=encuesta_in.origen_viaje,
            historial_pasajero=encuesta_in.historial_pasajero,
            experiencia_comentario=encuesta_in.experiencia_comentario,
            transporte_anterior=encuesta_in.transporte_anterior,
            transporte_anterior_comentario=encuesta_in.transporte_anterior_comentario,
            evaluacion_horario_salida=encuesta_in.evaluacion_horario_salida,
            sugerencia_horario_salida=encuesta_in.sugerencia_horario_salida,
            evaluacion_horario_llegada=encuesta_in.evaluacion_horario_llegada,
            sugerencia_horario_llegada=encuesta_in.sugerencia_horario_llegada,
            calificacion_limpieza=encuesta_in.calificacion_limpieza,
            calificacion_climatizacion=encuesta_in.calificacion_climatizacion,
            calificacion_conduccion=encuesta_in.calificacion_conduccion,
            calificacion_atencion=encuesta_in.calificacion_atencion,
            calificacion_calidad_general=encuesta_in.calificacion_calidad_general,
            bus=encuesta_in.bus,
            conductor1=encuesta_in.conductor1,
            conductor2=encuesta_in.conductor2,
            auxiliar=encuesta_in.auxiliar,
            nombre_pasajero=encuesta_in.nombre_pasajero,
            telefono_pasajero=encuesta_in.telefono_pasajero,
            estado=encuesta_in.estado,
            fecha_rellamada=encuesta_in.fecha_rellamada
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    @staticmethod
    def get_encuestas_paginado(db: Session, page: int = 1, limit: int = 50) -> List[EncuestaSatisfaccionModel]:
        """
        Retorna la lista de encuestas ingresadas con paginación, ordenadas por fecha descendente.
        """
        skip = (page - 1) * limit
        return db.query(EncuestaSatisfaccionModel)\
                 .order_by(EncuestaSatisfaccionModel.creado_en.desc())\
                 .offset(skip)\
                 .limit(limit)\
                 .all()

    @staticmethod
    def get_total_encuestas(db: Session) -> int:
        """
        Retorna el conteo total de encuestas registradas.
        """
        return db.query(func.count(EncuestaSatisfaccionModel.id)).scalar() or db.query(EncuestaSatisfaccionModel).count()

    @staticmethod
    def get_encuesta_by_id(db: Session, encuesta_id: int) -> Optional[EncuestaSatisfaccionModel]:
      """
      Retorna una encuesta específica por su ID.
      """
      return db.query(EncuestaSatisfaccionModel).filter(EncuestaSatisfaccionModel.id == encuesta_id).first()

    @staticmethod
    def get_encuesta_by_id_pasaje(db: Session, id_pasaje: str) -> Optional[EncuestaSatisfaccionModel]:
        """
        Retorna una encuesta específica por su id_pasaje.
        """
        return db.query(EncuestaSatisfaccionModel).filter(EncuestaSatisfaccionModel.id_pasaje == id_pasaje).first()

    @staticmethod
    def update_encuesta(db: Session, encuesta_id: int, data: dict) -> Optional[EncuestaSatisfaccionModel]:
        """
        Actualiza los campos de una encuesta existente.
        """
        db_obj = db.query(EncuestaSatisfaccionModel).filter(EncuestaSatisfaccionModel.id == encuesta_id).first()
        if not db_obj:
            return None
        for key, value in data.items():
            setattr(db_obj, key, value)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    @staticmethod
    def delete_encuesta(db: Session, encuesta_id: int) -> bool:
        """
        Elimina físicamente una encuesta por su ID.
        """
        db_obj = db.query(EncuestaSatisfaccionModel).filter(EncuestaSatisfaccionModel.id == encuesta_id).first()
        if not db_obj:
            return False
        db.delete(db_obj)
        db.commit()
        return True
