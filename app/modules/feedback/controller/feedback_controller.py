from sqlalchemy.orm import Session
from datetime import date
from typing import Optional, List
from app.modules.feedback.service.feedback_service import FeedbackService


class FeedbackController:
    @staticmethod
    def _build_filters(
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        ruta: Optional[List[str]] = None,
        bus: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        contactado: Optional[bool] = None,
        origen_web: Optional[List[str]] = None,
        clasificacion: Optional[List[str]] = None,
        pasaje: Optional[str] = None,
    ) -> dict:
        """Centraliza la construcción del diccionario de filtros con rangos por defecto."""
        from datetime import timedelta

        # Si no hay fechas y no se busca un pasaje específico, limitamos a los últimos 30 días para optimizar carga
        if not fecha_inicio and not fecha_fin and not pasaje:
            fecha_fin = date.today()
            fecha_inicio = fecha_fin - timedelta(days=30)

        return {
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
            "ruta": ruta,
            "bus": bus,
            "conductor": conductor,
            "contactado": contactado,
            "origen_web": origen_web,
            "clasificacion": clasificacion,
            "pasaje": pasaje,
        }

    @staticmethod
    def get_feedbacks(
        db: Session,
        page: int,
        limit: Optional[int] = None,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        ruta: Optional[List[str]] = None,
        bus: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        contactado: Optional[bool] = None,
        origen_web: Optional[List[str]] = None,
        clasificacion: Optional[List[str]] = None,
        pasaje: Optional[str] = None,
    ):
        f = FeedbackController._build_filters(
            fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
        )
        return FeedbackService.get_feedbacks(db, page, limit, **f)

    @staticmethod
    def get_by_id(db: Session, feedback_id: str):
        return FeedbackService.get_by_id(db, feedback_id)

    @staticmethod
    def update_feedback(db: Session, feedback_id: str, data: dict):
        return FeedbackService.update_feedback(db, feedback_id, data)

    @staticmethod
    def get_kpi_summary(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        ruta: Optional[List[str]] = None,
        bus: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        contactado: Optional[bool] = None,
        origen_web: Optional[List[str]] = None,
        clasificacion: Optional[List[str]] = None,
        pasaje: Optional[str] = None,
    ):
        f = FeedbackController._build_filters(
            fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
        )
        return FeedbackService.get_kpi_summary(db, **f)

    @staticmethod
    def get_metrics_by_route(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        ruta: Optional[List[str]] = None,
        bus: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        contactado: Optional[bool] = None,
        origen_web: Optional[List[str]] = None,
        clasificacion: Optional[List[str]] = None,
        pasaje: Optional[str] = None,
    ):
        f = FeedbackController._build_filters(
            fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
        )
        return FeedbackService.get_metrics_by_route(db, **f)

    @staticmethod
    def get_metrics_by_conductor(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        ruta: Optional[List[str]] = None,
        bus: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        contactado: Optional[bool] = None,
        origen_web: Optional[List[str]] = None,
        clasificacion: Optional[List[str]] = None,
        pasaje: Optional[str] = None,
    ):
        f = FeedbackController._build_filters(
            fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
        )
        return FeedbackService.get_metrics_by_conductor(db, **f)

    @staticmethod
    def get_metrics_by_time(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        ruta: Optional[List[str]] = None,
        bus: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        contactado: Optional[bool] = None,
        origen_web: Optional[List[str]] = None,
        clasificacion: Optional[List[str]] = None,
        pasaje: Optional[str] = None,
    ):
        f = FeedbackController._build_filters(
            fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
        )
        return FeedbackService.get_metrics_by_time(db, **f)

    @staticmethod
    def get_metrics_by_source(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        ruta: Optional[List[str]] = None,
        bus: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        contactado: Optional[bool] = None,
        origen_web: Optional[List[str]] = None,
        clasificacion: Optional[List[str]] = None,
        pasaje: Optional[str] = None,
    ):
        f = FeedbackController._build_filters(
            fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
        )
        return FeedbackService.get_metrics_by_source(db, **f)

    @staticmethod
    def get_dashboard(
        db: Session,
        page: int = 1,
        limit: Optional[int] = None,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        ruta: Optional[List[str]] = None,
        bus: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        contactado: Optional[bool] = None,
        origen_web: Optional[List[str]] = None,
        clasificacion: Optional[List[str]] = None,
        pasaje: Optional[str] = None,
        include_list: bool = True,
    ):
        f = FeedbackController._build_filters(
            fecha_inicio, fecha_fin, ruta, bus, conductor, contactado, origen_web, clasificacion, pasaje
        )
        return FeedbackService.get_dashboard_data(db, page, limit, include_list, **f)
        return FeedbackService.get_dashboard_data(db, page, limit, include_list, **f)

    @staticmethod
    def search_ticket_data(db: Session, id_pasaje: str):
        """Busca los datos de un pasaje para autocompletar."""
        return FeedbackService.search_ticket_data(db, id_pasaje)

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
        return await FeedbackService.reevaluar_calificacion(
            db, feedback_id, puntualidad, servicio, calidad, limpieza, file
        )
