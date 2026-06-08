from sqlalchemy.orm import Session
from datetime import date
from typing import Optional, List
from app.modules.viajes.service.viajes_service import ViajesService

class ViajesController:
    @staticmethod
    def _build_filters(
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        dia_semana: Optional[str] = None,
        clasificacion: Optional[str] = None,
        n_bus: Optional[List[str]] = None,
        trayecto: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        hora_salida: Optional[List[str]] = None,
        ruta: Optional[List[str]] = None,
        fechas: Optional[List[date]] = None
    ) -> dict:
        """Centraliza la construcción del diccionario de filtros para el módulo de viajes."""
        return {
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
            "dia_semana": dia_semana,
            "clasificacion": clasificacion,
            "n_bus": n_bus,
            "trayecto": trayecto,
            "conductor": conductor,
            "hora_salida": hora_salida,
            "ruta": ruta,
            "fechas": fechas
        }

    @staticmethod
    def get_viajes(
        db: Session, 
        page: int, 
        limit: int, 
        fecha_inicio: Optional[date] = None, 
        fecha_fin: Optional[date] = None,
        dia_semana: Optional[str] = None,
        clasificacion: Optional[str] = None,
        n_bus: Optional[List[str]] = None,
        trayecto: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        hora_salida: Optional[List[str]] = None,
        ruta: Optional[List[str]] = None,
        fechas: Optional[List[date]] = None,
        lightweight: bool = False
    ):
        f = ViajesController._build_filters(
            fecha_inicio, fecha_fin, dia_semana, clasificacion, 
            n_bus, trayecto, conductor, hora_salida, ruta, fechas
        )
        return ViajesService.get_viajes(db, page, limit, lightweight=lightweight, **f)

    @staticmethod
    def get_stats_summary(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        dia_semana: Optional[str] = None,
        clasificacion: Optional[str] = None,
        trayecto: Optional[List[str]] = None,
        n_bus: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        hora_salida: Optional[List[str]] = None,
        ruta: Optional[List[str]] = None,
        fechas: Optional[List[date]] = None
    ):
        f = ViajesController._build_filters(
            fecha_inicio, fecha_fin, dia_semana, clasificacion, 
            n_bus, trayecto, conductor, hora_salida, ruta, fechas
        )
        return ViajesService.get_stats_summary(db, **f)

    @staticmethod
    def get_route_performance(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        dia_semana: Optional[str] = None,
        clasificacion: Optional[str] = None,
        n_bus: Optional[List[str]] = None,
        trayecto: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        hora_salida: Optional[List[str]] = None,
        ruta: Optional[List[str]] = None,
        fechas: Optional[List[date]] = None
    ):
        f = ViajesController._build_filters(
            fecha_inicio, fecha_fin, dia_semana, clasificacion, 
            n_bus, trayecto, conductor, hora_salida, ruta, fechas
        )
        return ViajesService.get_route_performance(db, **f)

    @staticmethod
    def get_classification_performance(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        dia_semana: Optional[str] = None,
        clasificacion: Optional[str] = None,
        n_bus: Optional[List[str]] = None,
        trayecto: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        hora_salida: Optional[List[str]] = None,
        ruta: Optional[List[str]] = None,
        fechas: Optional[List[date]] = None
    ):
        f = ViajesController._build_filters(
            fecha_inicio, fecha_fin, dia_semana, clasificacion, 
            n_bus, trayecto, conductor, hora_salida, ruta, fechas
        )
        return ViajesService.get_classification_performance(db, **f)

    @staticmethod
    def get_daily_performance(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        dia_semana: Optional[str] = None,
        clasificacion: Optional[str] = None,
        n_bus: Optional[List[str]] = None,
        trayecto: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        hora_salida: Optional[List[str]] = None,
        ruta: Optional[List[str]] = None,
        fechas: Optional[List[date]] = None
    ):
        f = ViajesController._build_filters(
            fecha_inicio, fecha_fin, dia_semana, clasificacion, 
            n_bus, trayecto, conductor, hora_salida, ruta, fechas
        )
        return ViajesService.get_daily_performance(db, **f)

    @staticmethod
    def get_sales_distribution(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        dia_semana: Optional[str] = None,
        clasificacion: Optional[str] = None,
        n_bus: Optional[List[str]] = None,
        trayecto: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        hora_salida: Optional[List[str]] = None,
        ruta: Optional[List[str]] = None,
        fechas: Optional[List[date]] = None
    ):
        f = ViajesController._build_filters(
            fecha_inicio, fecha_fin, dia_semana, clasificacion, 
            n_bus, trayecto, conductor, hora_salida, ruta, fechas
        )
        return ViajesService.get_sales_distribution(db, **f)

    @staticmethod
    def get_dynamic_catalogs(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        dia_semana: Optional[str] = None,
        clasificacion: Optional[str] = None,
        n_bus: Optional[List[str]] = None,
        trayecto: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        hora_salida: Optional[List[str]] = None,
        ruta: Optional[List[str]] = None,
        fechas: Optional[List[date]] = None
    ):
        f = ViajesController._build_filters(
            fecha_inicio, fecha_fin, dia_semana, clasificacion, 
            n_bus, trayecto, conductor, hora_salida, ruta, fechas
        )
        return ViajesService.get_dynamic_catalogs(db, **f)

    @staticmethod
    def get_pasajes_contactos(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        dia_semana: Optional[str] = None,
        clasificacion: Optional[str] = None,
        trayecto: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        n_bus: Optional[List[str]] = None,
        hora_salida: Optional[List[str]] = None,
        ruta: Optional[List[str]] = None,
        fechas: Optional[List[date]] = None
    ):
        f = ViajesController._build_filters(
            fecha_inicio, fecha_fin, dia_semana, clasificacion,
            n_bus, trayecto, conductor, hora_salida, ruta, fechas
        )
        return ViajesService.get_pasajes_contactos(db, **f)

    @staticmethod
    def get_pasajes_contactos_count(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        dia_semana: Optional[str] = None,
        clasificacion: Optional[str] = None,
        trayecto: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        n_bus: Optional[List[str]] = None,
        hora_salida: Optional[List[str]] = None,
        ruta: Optional[List[str]] = None,
        fechas: Optional[List[date]] = None
    ):
        f = ViajesController._build_filters(
            fecha_inicio, fecha_fin, dia_semana, clasificacion,
            n_bus, trayecto, conductor, hora_salida, ruta, fechas
        )
        return ViajesService.get_pasajes_contactos_count(db, **f)

    @staticmethod
    def get_multi_dashboard(
        db: Session,
        page: int = 1,
        limit: int = 100,
        threshold: float = 30.0,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        dia_semana: Optional[str] = None,
        clasificacion: Optional[str] = None,
        n_bus: Optional[List[str]] = None,
        trayecto: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        hora_salida: Optional[List[str]] = None,
        ruta: Optional[List[str]] = None,
        fechas: Optional[List[date]] = None
    ):
        f = ViajesController._build_filters(
            fecha_inicio, fecha_fin, dia_semana, clasificacion, 
            n_bus, trayecto, conductor, hora_salida, ruta, fechas
        )
        return ViajesService.get_multi_dashboard_data(db, page, limit, threshold, **f)

    @staticmethod
    def get_low_occupancy(
        db: Session,
        threshold: float,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        dia_semana: Optional[str] = None,
        clasificacion: Optional[str] = None,
        n_bus: Optional[List[str]] = None,
        trayecto: Optional[List[str]] = None,
        conductor: Optional[List[str]] = None,
        hora_salida: Optional[List[str]] = None,
        ruta: Optional[List[str]] = None,
        fechas: Optional[List[date]] = None
    ):
        f = ViajesController._build_filters(
            fecha_inicio, fecha_fin, dia_semana, clasificacion, 
            n_bus, trayecto, conductor, hora_salida, ruta, fechas
        )
        return ViajesService.get_low_occupancy(db, threshold, **f)

    @staticmethod
    def get_stats_especiales_blanco(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None
    ):
        return ViajesService.get_stats_especiales_blanco(db, fecha_inicio, fecha_fin)

    @staticmethod
    def get_viajes_especiales_blanco(
        db: Session,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None
    ):
        return ViajesService.get_viajes_especiales_blanco(db, fecha_inicio, fecha_fin)

