from sqlalchemy.orm import Session
from typing import Optional
from app.modules.feedback.repository.feedback_repository import FeedbackRepository
from app.modules.feedback.schemas.feedback_schema import (
    FeedbackKPISummary,
    FeedbackMetric,
    FeedbackDashboard,
    FeedbackListResponse,
)
from concurrent.futures import ThreadPoolExecutor
from app.core.database import SessionLocal
from datetime import date, timedelta


class FeedbackService:
    @staticmethod
    def get_feedbacks(db: Session, page: int = 1, limit: Optional[int] = None, total_count: Optional[int] = None, **f):
        """Retorna el listado paginado de feedbacks."""
        skip = (page - 1) * limit if limit is not None else 0
        data, total = FeedbackRepository.get_all(db, skip=skip, limit=limit, total_count=total_count, **f)
        return FeedbackListResponse(total=total, page=page, limit=limit, data=data)

    @staticmethod
    def get_by_id(db: Session, feedback_id: str):
        return FeedbackRepository.get_by_id(db, feedback_id)

    @staticmethod
    def update_feedback(db: Session, feedback_id: str, data: dict):
        return FeedbackRepository.update(db, feedback_id, data)

    @staticmethod
    def get_kpi_summary(db: Session, **f):
        """Calcula el resumen de KPIs generales."""
        summary_raw = FeedbackRepository.get_kpi_summary(db, **f)

        if not summary_raw:
            return FeedbackKPISummary(
                promedio_puntualidad=0, promedio_servicio=0, promedio_calidad=0,
                promedio_limpieza=0, promedio_total=0, cantidad_total=0,
                cantidad_contactados=0, porcentaje_contactados=0
            )

        cantidad_total = int(summary_raw.cantidad_total or 0)
        cantidad_contactados = int(summary_raw.cantidad_contactados or 0)

        return FeedbackKPISummary(
            promedio_puntualidad=round(float(summary_raw.promedio_puntualidad or 0), 2),
            promedio_servicio=round(float(summary_raw.promedio_servicio or 0), 2),
            promedio_calidad=round(float(summary_raw.promedio_calidad or 0), 2),
            promedio_limpieza=round(float(summary_raw.promedio_limpieza or 0), 2),
            promedio_total=round(float(summary_raw.promedio_total or 0), 2),
            cantidad_total=cantidad_total,
            cantidad_contactados=cantidad_contactados,
            porcentaje_contactados=round(
                (
                    (cantidad_contactados / cantidad_total * 100)
                    if cantidad_total > 0
                    else 0
                ),
                2,
            ),
        )

    @staticmethod
    def get_metrics_by_route(db: Session, **f):
        """Retorna promedios agrupados por ruta."""
        routes_raw = FeedbackRepository.get_metrics_by_route(db, **f)
        return [
            FeedbackMetric(
                label=r.label or "Sin Ruta",
                promedio=round(float(r.promedio or 0), 2),
                cantidad=int(r.cantidad or 0),
            )
            for r in routes_raw
        ]

    @staticmethod
    def get_metrics_by_conductor(db: Session, **f):
        """Retorna promedios agrupados por conductor."""
        cond_raw = FeedbackRepository.get_metrics_by_conductor(db, **f)
        return [
            FeedbackMetric(
                label=c.label or "Sin Conductor",
                promedio=round(float(c.promedio or 0), 2),
                cantidad=int(c.cantidad or 0),
            )
            for c in cond_raw
        ]

    @staticmethod
    def get_metrics_by_time(db: Session, **f):
        """Retorna conteos y promedios agrupados por tiempo."""
        res = FeedbackRepository.get_metrics_by_time(db, **f)
        return [
            FeedbackMetric(
                label=r.label or "N/A",
                promedio=round(float(r.promedio or 0), 2),
                cantidad=int(r.cantidad or 0),
            )
            for r in res
        ]

    @staticmethod
    def get_metrics_by_week(db: Session, **f):
        """Retorna conteos y promedios agrupados por semana."""
        res = FeedbackRepository.get_metrics_by_week(db, **f)
        return [
            FeedbackMetric(
                label=r.label or "N/A",
                promedio=round(float(r.promedio or 0), 2),
                cantidad=int(r.cantidad or 0),
            )
            for r in res
        ]

    @staticmethod
    def get_metrics_by_source(db: Session, **f):
        """Retorna conteos y promedios por canal."""
        res = FeedbackRepository.get_metrics_by_source(db, **f)
        return [
            FeedbackMetric(
                label=r.label or "Web",
                promedio=round(float(r.promedio or 0), 2),
                cantidad=int(r.cantidad or 0),
            )
            for r in res
        ]

    @staticmethod
    def get_metrics_by_category(db: Session, **f):
        """Retorna el conteo de reclamos críticos por dimensión."""
        res = FeedbackRepository.get_metrics_by_category(db, **f)
        return [
            FeedbackMetric(label=c["label"], promedio=0, cantidad=c["cantidad"])
            for c in res
        ]

    @staticmethod
    def get_dashboard_data(
        db: Session, page: int = 1, limit: Optional[int] = None, include_list: bool = True, **f
    ):
        """Orquesta la obtención de todos los datos en paralelo para máxima velocidad."""
        def run_query(func_name, filters):
            # Crear una nueva sesión para cada hilo (SQLAlchemy sessions no son thread-safe)
            new_db = SessionLocal()
            try:
                method = getattr(FeedbackService, func_name)
                return method(new_db, **filters)
            except Exception as e:
                print(f"Error in parallel query {func_name}: {e}")
                return None
            finally:
                new_db.close()

        def run_query_repo(func_name, filters):
            new_db = SessionLocal()
            try:
                method = getattr(FeedbackRepository, func_name)
                return method(new_db, **filters)
            finally:
                new_db.close()

        # Preparamos los filtros especiales
        current_year = date.today().year
        last_month_start = date.today() - timedelta(days=30)
        
        # El gráfico de evolución general ahora solo muestra el año presente por solicitud del usuario
        f_general = {**f, "fecha_inicio": date(current_year, 1, 1), "fecha_fin": date(current_year, 12, 31)}
        f_weekly = {**f, "fecha_inicio": last_month_start, "fecha_fin": date.today()}

        with ThreadPoolExecutor(max_workers=10) as executor:
            # 1. Métricas en paralelo (Primero las que nos dan el total)
            future_summary = executor.submit(run_query, "get_kpi_summary", f)
            future_route = executor.submit(run_query, "get_metrics_by_route", f)
            future_conductor = executor.submit(run_query, "get_metrics_by_conductor", f)
            future_time = executor.submit(run_query, "get_metrics_by_time", f)
            future_source = executor.submit(run_query, "get_metrics_by_source", f)
            future_category = executor.submit(run_query, "get_metrics_by_category", f)
            
            # 2. Evolución independiente
            future_time_general = executor.submit(run_query, "get_metrics_by_time", f_general)
            future_week_recent = executor.submit(run_query, "get_metrics_by_week", f_weekly)

            # Esperamos el summary para tener el total y pasarlo al listado si es posible
            summary = future_summary.result()
            total_count = summary.cantidad_total

            # 3. Lista de feedbacks (opcional) - Ahora podemos pasarle el total_count
            future_list = None
            if include_list:
                future_list = executor.submit(run_query, "get_feedbacks", {**f, "page": page, "limit": limit, "total_count": total_count})
            else:
                total = total_count

            # Recolectar el resto de resultados
            by_route = future_route.result()
            by_conductor = future_conductor.result()
            by_time = future_time.result()
            by_source = future_source.result()
            by_category = future_category.result()
            by_time_general = future_time_general.result()
            by_week_recent = future_week_recent.result()

            feedbacks_res_data = []
            total = total_count
            if include_list:
                res_list = future_list.result()
                if res_list:
                    feedbacks_res_data = res_list.data
                    total = res_list.total

        return FeedbackDashboard(
            feedbacks=feedbacks_res_data,
            summary=summary,
            by_route=by_route,
            by_conductor=by_conductor,
            by_time=by_time,
            by_time_general=by_time_general,
            by_week_recent=by_week_recent,
            by_source=by_source,
            by_category=by_category,
            total=total,
        )

    @staticmethod
    def search_ticket_data(db: Session, id_pasaje: str):
        """Busca los datos de un pasaje y su servicio asociado en las tablas raw."""
        return FeedbackRepository.search_ticket_data(db, id_pasaje)

    @staticmethod
    async def reevaluar_calificacion(
        db: Session,
        feedback_id: str,
        puntualidad: float,
        servicio: float,
        calidad: float,
        limpieza: float,
        file
    ):
        import os
        import shutil
        from fastapi import HTTPException
        from app.modules.feedback.models.feedback_model import EvidenciaCalificacionesModel, FeedbackGestionModel
        
        # 1. Obtener el feedback unificado
        feedback = FeedbackRepository.get_by_id(db, feedback_id)
        if not feedback:
            raise HTTPException(status_code=404, detail="Feedback no encontrado")
            
        # 2. Subir y guardar el archivo de evidencia
        pasaje_id = str(feedback.pasajes)
        upload_dir = os.path.join("uploads", "feedback", pasaje_id)
        os.makedirs(upload_dir, exist_ok=True)
        
        file_path = os.path.join(upload_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        archivo_url = f"/uploads/feedback/{pasaje_id}/{file.filename}"
        
        # 3. Guardar el registro de evidencia en la base de datos
        evidencia = EvidenciaCalificacionesModel(
            pasaje_id=pasaje_id,
            archivo_nombre=file.filename,
            archivo_url=archivo_url
        )
        db.add(evidencia)
        
        # 4. Actualizar las calificaciones en la tabla raw respectiva
        try:
            pasaje_val = int(feedback.pasajes)
        except (ValueError, TypeError):
            pasaje_val = None
            
        origen_web = (feedback.origen_web or "").lower().strip()
        nombre_completo = feedback.nombre_cliente
        fecha_dt = feedback.fecha_salida
        
        # Calcular nueva total_puntuacion
        if "kupos" in origen_web:
            total_puntuacion = (puntualidad + servicio + calidad) / 3.0
        else:
            total_puntuacion = (puntualidad + servicio + calidad + limpieza) / 4.0
            
        from sqlalchemy import text
        
        if "chilepasajes" in origen_web:
            sql = text("""
                UPDATE raw.calificaciones_chilepasajes
                SET "desglose_-_puntualidad" = :puntualidad,
                    "desglose_-_atenci\xf3n_del_asistente" = :servicio,
                    "desglose_-_calidad_del_servicio" = :calidad,
                    "desglose_-_limpieza" = :limpieza,
                    calidad_del_viaje = :total_puntuacion
                WHERE id_boleto = :pasaje_id
                  AND nombre = :nombre_completo
                  AND to_date(regexp_replace(fecha_del_viaje, '[^0-9]', '', 'g'), 'DDMMYYYY') = :fecha_dt;
            """)
            db.execute(sql, {
                "puntualidad": puntualidad,
                "servicio": servicio,
                "calidad": calidad,
                "limpieza": limpieza,
                "total_puntuacion": total_puntuacion,
                "pasaje_id": pasaje_val,
                "nombre_completo": nombre_completo,
                "fecha_dt": fecha_dt
            })
            
        elif "kupos" in origen_web:
            sql = text("""
                UPDATE raw.calificaciones_kupos
                SET puntualidad = :puntualidad,
                    servicio_atencion = :servicio,
                    calidad_bus = :calidad,
                    ranking_final = :total_puntuacion
                WHERE pnr = :pasaje_id
                  AND cliente = :nombre_completo
                  AND to_date(regexp_replace(fecha, '[^0-9]', '', 'g'), 'DDMMYYYY') = :fecha_dt;
            """)
            db.execute(sql, {
                "puntualidad": puntualidad,
                "servicio": servicio,
                "calidad": calidad,
                "total_puntuacion": total_puntuacion,
                "pasaje_id": pasaje_id,
                "nombre_completo": nombre_completo,
                "fecha_dt": fecha_dt
            })
            
        elif "recorrido" in origen_web:
            sql = text("""
                UPDATE raw.calificaciones_recorrido
                SET puntualidad = :puntualidad,
                    servicio = :servicio,
                    calidad = :calidad,
                    limpieza = :limpieza
                WHERE pasajes = :pasaje_id
                  AND nombre_completo = :nombre_completo
                  AND to_date(regexp_replace(fecha_salida, '[^0-9]', '', 'g'), 'DDMMYYYY') = :fecha_dt;
            """)
            db.execute(sql, {
                "puntualidad": int(puntualidad),
                "servicio": int(servicio),
                "calidad": int(calidad),
                "limpieza": int(limpieza),
                "pasaje_id": pasaje_id,
                "nombre_completo": nombre_completo,
                "fecha_dt": fecha_dt
            })
            
        # 5. Buscar o crear el registro en feedback_gestion para poner re_evaluada = True
        gestion = db.query(FeedbackGestionModel).filter(
            FeedbackGestionModel.pasaje_id == pasaje_val,
            FeedbackGestionModel.nombre_cliente == feedback.nombre_cliente,
            FeedbackGestionModel.fecha_salida == feedback.fecha_salida,
            FeedbackGestionModel.web == feedback.origen_web
        ).first()
        
        if not gestion:
            gestion = FeedbackGestionModel(
                pasaje_id=pasaje_val,
                nombre_cliente=feedback.nombre_cliente,
                fecha_salida=feedback.fecha_salida,
                web=feedback.origen_web
            )
            db.add(gestion)
            
        gestion.re_evaluada = True
        db.commit()
        
        # Retornamos el FeedbackModel actualizado
        db.expire_all()
        return FeedbackRepository.get_by_id(db, feedback_id)
