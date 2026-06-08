from sqlalchemy.orm import Session, Query
from sqlalchemy import func, cast, String, Float, or_, and_, Integer, case
from app.modules.feedback.models.feedback_model import FeedbackModel, FeedbackGestionModel
from datetime import date
from typing import List, Dict, Any, Optional, Union


class FeedbackRepository:
    @staticmethod
    def _clean_numeric(col):
        """Limpia strings numéricos o asegura que sean Float."""
        # En la nueva vista, las columnas ya vienen como DOUBLE PRECISION
        return cast(col, Float)

    @staticmethod
    def _apply_filters(query: Query, db: Session, **f) -> Query:
        """Aplica filtros comunes de fecha, ruta, bus y conductor."""
        # Filtrar siempre los que tienen pasaje nulo por solicitud del usuario
        # query = query.filter(FeedbackModel.pasajes.isnot(None))

        has_pasaje = bool(f.get("pasaje"))

        if f.get("fecha_inicio") and not f.get("ignore_dates") and not has_pasaje:
            query = query.filter(FeedbackModel.fecha_salida >= f["fecha_inicio"])
        if f.get("fecha_fin") and not f.get("ignore_dates") and not has_pasaje:
            query = query.filter(FeedbackModel.fecha_salida <= f["fecha_fin"])

        if f.get("pasaje"):
            query = query.filter(FeedbackModel.pasajes.ilike(f"%{f['pasaje']}%"))

        if f.get("ruta"):
            rutas = f["ruta"]
            if isinstance(rutas, str):
                rutas = [rutas]
            query = query.filter(FeedbackModel.ruta.in_(rutas))

        if f.get("bus"):
            buses = f["bus"]
            if isinstance(buses, str):
                buses = [buses]
            query = query.filter(FeedbackModel.bus.in_(buses))

        if f.get("conductor"):
            conds = f["conductor"]
            if isinstance(conds, str):
                conds = [conds]
            
            cond_filters = []
            for cond in conds:
                if not cond:
                    continue
                # Estandarizar, limpiar espacios y saltos de línea del conductor buscado
                clean_name = cond.upper().strip()
                clean_name = " ".join(clean_name.split())
                
                # Ignorar palabras/conectores muy cortos para evitar falsos positivos
                ignore_words = {'DE', 'DEL', 'LA', 'EL', 'Y'}
                tokens = [t for t in clean_name.split() if len(t) > 1 and t not in ignore_words]
                
                if not tokens:
                    continue
                
                # Para coincidir con conductor1, conductor2 o auxiliar, TODOS los tokens
                # deben estar presentes en esa columna (búsqueda independiente del orden)
                c1_match = []
                c2_match = []
                aux_match = []
                for token in tokens:
                    c1_match.append(FeedbackModel.conductor1.ilike(f"%{token}%"))
                    c2_match.append(FeedbackModel.conductor2.ilike(f"%{token}%"))
                    aux_match.append(FeedbackModel.auxiliar.ilike(f"%{token}%"))
                
                cond_filters.append(
                    or_(
                        and_(*c1_match),
                        and_(*c2_match),
                        and_(*aux_match)
                    )
                )
            
            if cond_filters:
                query = query.filter(or_(*cond_filters))

        if f.get("contactado") is not None:
            contactado_val = "true" if f["contactado"] else "false"
            query = query.filter(FeedbackModel.contactado == contactado_val)

        if f.get("origen_web"):
            origenes = f["origen_web"]
            if isinstance(origenes, str):
                origenes = [origenes]
            query = query.filter(FeedbackModel.origen_web.in_(origenes))

        if f.get("clasificacion"):
            clasifics = f["clasificacion"]
            if isinstance(clasifics, str):
                clasifics = [clasifics]
            
            # Filtramos directamente por el campo clasificacion del modelo de feedback
            # que es lo que el usuario ve en la tabla y lo que viene de la vista.
            query = query.filter(func.trim(FeedbackModel.clasificacion).in_(clasifics))

        return query

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: Optional[int] = 20, total_count: Optional[int] = None, **f):
        """Obtiene el listado de feedbacks con filtros y paginación."""
        if limit is None:
            limit = 20
        query = db.query(FeedbackModel)
        query = FeedbackRepository._apply_filters(query, db, **f)
        
        total = total_count
        if total is None:
            total = query.count()

        query = query.order_by(FeedbackModel.fecha_salida.desc()).offset(skip)

        if limit is not None:
            query = query.limit(limit)

        results = query.all()
        return results, total

    @staticmethod
    def get_count(db: Session, **f):
        query = db.query(func.count(FeedbackModel.pasajes))
        query = FeedbackRepository._apply_filters(query, db, **f)
        return query.scalar()

    @staticmethod
    def get_kpi_summary(db: Session, **f):
        """Obtiene promedios generales de satisfacción y conteos."""
        query = db.query(
            func.avg(
                func.coalesce(FeedbackModel.puntualidad, FeedbackModel.total_punt_web)
            ).label("promedio_puntualidad"),
            func.avg(
                func.coalesce(FeedbackModel.servicio, FeedbackModel.total_punt_web)
            ).label("promedio_servicio"),
            func.avg(
                func.coalesce(FeedbackModel.calidad, FeedbackModel.total_punt_web)
            ).label("promedio_calidad"),
            func.avg(
                func.coalesce(FeedbackModel.limpieza, FeedbackModel.total_punt_web)
            ).label("promedio_limpieza"),
            func.avg(FeedbackModel.total_punt_web).label("promedio_total"),
            func.count().label("cantidad_total"),
            func.sum(
                case(
                    (FeedbackModel.contactado == "true", 1),
                    (FeedbackModel.contactado == "SI", 1),
                    (FeedbackModel.contactado == "1", 1),
                    else_=0,
                )
            ).label("cantidad_contactados"),
        )
        query = FeedbackRepository._apply_filters(query, db, **f)
        return query.first()

    @staticmethod
    def get_metrics_by_route(db: Session, **f):
        """Calcula el puntaje promedio por ruta."""
        query = db.query(
            FeedbackModel.ruta.label("label"),
            func.avg(FeedbackModel.total_punt_web).label("promedio"),
            func.count().label("cantidad"),
        ).group_by(FeedbackModel.ruta)
        query = FeedbackRepository._apply_filters(query, db, **f)
        return query.order_by(func.avg(FeedbackModel.total_punt_web).desc()).all()

    @staticmethod
    def get_metrics_by_conductor(db: Session, **f):
        """Calcula el puntaje promedio agrupando por conductor1, conductor2 y auxiliar conjuntamente."""
        from sqlalchemy import select, union_all
        
        # 1. Base query con todos los filtros aplicados
        base_query = db.query(
            FeedbackModel.conductor1,
            FeedbackModel.conductor2,
            FeedbackModel.auxiliar,
            FeedbackModel.total_punt_web
        )
        base_query = FeedbackRepository._apply_filters(base_query, db, **f)
        subq = base_query.subquery()

        # 2. Desenrollar las tres columnas en una sola usando UNION ALL
        q1 = select(subq.c.conductor1.label("conductor"), subq.c.total_punt_web.label("punt")).where(subq.c.conductor1.isnot(None))
        q2 = select(subq.c.conductor2.label("conductor"), subq.c.total_punt_web.label("punt")).where(subq.c.conductor2.isnot(None))
        q3 = select(subq.c.auxiliar.label("conductor"), subq.c.total_punt_web.label("punt")).where(subq.c.auxiliar.isnot(None))
        
        union_q = union_all(q1, q2, q3).subquery()

        # 3. Agrupar la UNION resultante
        query = db.query(
            union_q.c.conductor.label("label"),
            func.avg(union_q.c.punt).label("promedio"),
            func.count().label("cantidad")
        ).group_by(union_q.c.conductor).order_by(func.avg(union_q.c.punt).desc())
        
        return query.all()

    @staticmethod
    def get_by_id(db: Session, feedback_id: Union[int, str]):
        return (
            db.query(FeedbackModel).filter(FeedbackModel.pasajes == str(feedback_id)).first()
        )

    @staticmethod
    def update(db: Session, feedback_id: Union[int, str], data: Dict[str, Any]):
        # 1. Obtener la calificación correspondiente para conocer el cliente, fecha y canal
        feedback = FeedbackRepository.get_by_id(db, feedback_id)
        if not feedback:
            return None
            
        try:
            pasaje_val = int(feedback.pasajes)
        except (ValueError, TypeError):
            pasaje_val = None

        # 2. Buscar si ya existe una entrada en gestion con los mismos datos unificados
        gestion = db.query(FeedbackGestionModel).filter(
            FeedbackGestionModel.pasaje_id == pasaje_val,
            FeedbackGestionModel.nombre_cliente == feedback.nombre_cliente,
            FeedbackGestionModel.fecha_salida == feedback.fecha_salida,
            FeedbackGestionModel.web == feedback.origen_web
        ).first()
        
        if not gestion:
            # Si no existe, la creamos con los campos relacionales correctos
            gestion = FeedbackGestionModel(
                pasaje_id=pasaje_val,
                nombre_cliente=feedback.nombre_cliente,
                fecha_salida=feedback.fecha_salida,
                web=feedback.origen_web
            )
            db.add(gestion)
        
        # 3. Mapeamos los campos del schema a la tabla
        if "clasificacion_gestion" in data:
            gestion.clasificacion = data["clasificacion_gestion"]
        if "observaciones" in data:
            gestion.observaciones = data["observaciones"]
        if "contactado" in data:
            val = data["contactado"]
            if isinstance(val, bool):
                gestion.contactado = "true" if val else "false"
            elif isinstance(val, str):
                gestion.contactado = "true" if val.lower() == "true" else "false"
            else:
                gestion.contactado = "false"
        if "reevaluacion_solicitada" in data:
            gestion.reevaluacion_solicitada = data["reevaluacion_solicitada"]
            
        db.commit()
        db.refresh(gestion)
        
        # Retornamos el FeedbackModel actualizado (que reflejará los cambios de la tabla de gestión via JOIN)
        return FeedbackRepository.get_by_id(db, feedback_id)

    @staticmethod
    def get_metrics_by_time(db: Session, **f):
        """Agrupa la cantidad y promedio de reclamos por mes y año."""
        query = db.query(
            func.to_char(FeedbackModel.fecha_salida, "YYYY-MM").label("label"),
            func.avg(FeedbackModel.total_punt_web).label("promedio"),
            func.count().label("cantidad"),
        ).group_by(func.to_char(FeedbackModel.fecha_salida, "YYYY-MM"))
        query = FeedbackRepository._apply_filters(query, db, **f)
        return query.order_by(
            func.to_char(FeedbackModel.fecha_salida, "YYYY-MM")
        ).all()

    @staticmethod
    def get_metrics_by_week(db: Session, **f):
        """Agrupa por semana (año-semana)."""
        query = db.query(
            func.to_char(FeedbackModel.fecha_salida, 'IYYY-"W"IW').label("label"),
            func.avg(FeedbackModel.total_punt_web).label("promedio"),
            func.count().label("cantidad"),
        ).group_by(
            func.to_char(FeedbackModel.fecha_salida, 'IYYY-"W"IW')
        )
        query = FeedbackRepository._apply_filters(query, db, **f)
        return query.order_by(
            func.to_char(FeedbackModel.fecha_salida, 'IYYY-"W"IW')
        ).all()

    @staticmethod
    def get_metrics_by_source(db: Session, **f):
        """Distribución y promedio por canal de origen."""
        query = db.query(
            FeedbackModel.origen_web.label("label"),
            func.avg(FeedbackModel.total_punt_web).label("promedio"),
            func.count().label("cantidad"),
        ).group_by(FeedbackModel.origen_web)
        query = FeedbackRepository._apply_filters(query, db, **f)
        return query.all()

    @staticmethod
    def get_metrics_by_category(db: Session, **f):
        """Conteo de reclamos críticos (puntaje <= 3) por dimensión."""
        # Hacemos 4 queries simples o una con CASE WHEN
        # Para simplicidad y performance haremos aggregaciones condicionales
        query = db.query(
            func.sum(
                cast(
                    func.coalesce(
                        FeedbackModel.puntualidad, FeedbackModel.total_punt_web
                    )
                    <= 3,
                    Integer,
                )
            ).label("puntualidad"),
            func.sum(
                cast(
                    func.coalesce(FeedbackModel.servicio, FeedbackModel.total_punt_web)
                    <= 3,
                    Integer,
                )
            ).label("servicio"),
            func.sum(
                cast(
                    func.coalesce(FeedbackModel.calidad, FeedbackModel.total_punt_web)
                    <= 3,
                    Integer,
                )
            ).label("calidad"),
            func.sum(
                cast(
                    func.coalesce(FeedbackModel.limpieza, FeedbackModel.total_punt_web)
                    <= 3,
                    Integer,
                )
            ).label("limpieza"),
        )
        query = FeedbackRepository._apply_filters(query, db, **f)
        res = query.first()
        if not res:
            return [
                {"label": "Puntualidad", "cantidad": 0},
                {"label": "Servicio", "cantidad": 0},
                {"label": "Calidad", "cantidad": 0},
                {"label": "Limpieza", "cantidad": 0},
            ]
            
        return [
            {"label": "Puntualidad", "cantidad": int(res.puntualidad or 0)},
            {"label": "Servicio", "cantidad": int(res.servicio or 0)},
            {"label": "Calidad", "cantidad": int(res.calidad or 0)},
            {"label": "Limpieza", "cantidad": int(res.limpieza or 0)},
        ]

    @staticmethod
    def search_ticket_data(db: Session, id_pasaje: str):
        from sqlalchemy import text
        # Usamos CONCAT_WS para evitar que NULLs en nombre/apellido anulen el resultado
        # Usamos COALESCE para asegurar que campos requeridos por el schema no sean NULL
        # Si el servicio no existe en raw.servicios (viajes antiguos), hacemos fallback a raw.pasajes para ruta, origen, destino y fecha
        sql = text("""
            SELECT 
                p.id_pasaje::text, 
                CONCAT_WS(' ', NULLIF(TRIM(p.nombre), ''), NULLIF(TRIM(p.apellido), '')) as nombre_pasajero,
                p.telefono,
                p.asiento,
                COALESCE(p.id_servicio::text, '') as id_servicio,
                COALESCE(s.ruta, p.ruta) as ruta,
                COALESCE(s.origen, p.origen) as origen,
                COALESCE(s.destino, p.destino) as destino,
                COALESCE(s.fecha_salida, CAST(p.fecha_hora_salida AS date)) as fecha_salida,
                COALESCE(s.hora_salida, CAST(p.fecha_hora_salida AS time)::text) as hora_salida,
                s.conductor1,
                s.conductor2,
                s.auxiliar,
                s.nbus as bus
            FROM raw.pasajes p
            LEFT JOIN raw.servicios s ON p.id_servicio::text = s.servicio
            WHERE p.id_pasaje::text = :id_pasaje
        """)
        row = db.execute(sql, {"id_pasaje": id_pasaje}).first()
        if not row:
            return None
            
        result_dict = dict(row._mapping)
        
        # Consultar si ya existe encuesta
        sql_encuesta = text("""
            SELECT estado FROM public.encuestas_satisfaccion WHERE id_pasaje::text = :id_pasaje LIMIT 1
        """)
        enc_row = db.execute(sql_encuesta, {"id_pasaje": id_pasaje}).first()
        if enc_row:
            result_dict["ya_encuestado"] = True
            result_dict["encuesta_estado"] = enc_row.estado
        else:
            result_dict["ya_encuestado"] = False
            result_dict["encuesta_estado"] = None

        # Consultar si tiene encuestas previas con su número de teléfono para prevención de fatiga
        telefono = row.telefono
        historial_encuestas = {
            "total": 0,
            "ultimos_30_dias": 0,
            "ultimos_60_dias": 0,
            "ultimos_90_dias": 0
        }
        if telefono and telefono.strip():
            # Extraer solo dígitos del teléfono y tomar los últimos 9 caracteres
            import re
            tel_digitos = "".join(re.findall(r"\d+", telefono))
            tel_target = tel_digitos[-9:] if len(tel_digitos) >= 9 else tel_digitos

            sql_historial = text("""
                SELECT 
                    COUNT(*) as total,
                    COUNT(CASE WHEN creado_en >= NOW() - INTERVAL '30 days' THEN 1 END) as ultimos_30,
                    COUNT(CASE WHEN creado_en >= NOW() - INTERVAL '60 days' THEN 1 END) as ultimos_60,
                    COUNT(CASE WHEN creado_en >= NOW() - INTERVAL '90 days' THEN 1 END) as ultimos_90
                FROM public.encuestas_satisfaccion
                WHERE RIGHT(REGEXP_REPLACE(telefono_pasajero, '[^0-9]', '', 'g'), 9) = :telefono_target
            """)
            hist_row = db.execute(sql_historial, {"telefono_target": tel_target}).first()
            if hist_row:
                historial_encuestas["total"] = hist_row.total or 0
                historial_encuestas["ultimos_30_dias"] = hist_row.ultimos_30 or 0
                historial_encuestas["ultimos_60_dias"] = hist_row.ultimos_60 or 0
                historial_encuestas["ultimos_90_dias"] = hist_row.ultimos_90 or 0

        result_dict["historial_encuestas"] = historial_encuestas
        return result_dict
