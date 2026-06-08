from sqlalchemy.orm import Session
from datetime import date
from typing import Optional, List
from concurrent.futures import ThreadPoolExecutor
from app.core.database import SessionLocal
from app.modules.viajes.repository.viajes_repository import ViajesRepository
from app.modules.viajes.schemas.viajes_schema import (
    ViajesListResponse, 
    ViajeSummary, 
    SalesDistribution, 
    RoutePerformance,
    ClassificationPerformance,
    ViajeRead,
    ViajesDashboardFull,
    PasajesContactosResponse
)

class ViajesService:
    @staticmethod
    def _calculate_occupancy(passengers: float, seats: float) -> float:
        """Calcula el porcentaje de ocupación con redondeo a 2 decimales."""
        if not seats or seats <= 0: return 0.0
        return round((float(passengers) / float(seats)) * 100, 2)

    @staticmethod
    def get_viajes(db: Session, page: int, limit: int, lightweight: bool = False, **f):
        """Retorna el listado paginado de viajes con sus conductores."""
        skip = (page - 1) * limit
        data, total = ViajesRepository.get_all(db, skip, limit, lightweight=lightweight, **f)
        return ViajesListResponse(total=total, page=page, limit=limit, data=data)

    @staticmethod
    def get_stats_summary(db: Session, **f):
        """Resumen general de estadísticas (Boletos, Ventas, Ocupación)."""
        res = ViajesRepository.get_stats_summary(db, **f)
        if not res or not res.total_vjs:
            return ViajeSummary(total_boletos=0, total_venta_boleteria=0, total_venta_ruta=0, total_venta_general=0, ocupacion_promedio_dia=0, cantidad_viajes=0)
        
        ocup = ViajesService._calculate_occupancy(res.suma_boletos_totales or 0, res.suma_asientos or 0)
        return ViajeSummary(
            total_boletos=int(res.total_boletos or 0),
            total_venta_boleteria=res.total_venta_boleteria or 0,
            total_venta_ruta=res.total_venta_ruta or 0,
            total_venta_general=(res.total_venta_boleteria or 0) + (res.total_venta_ruta or 0),
            ocupacion_promedio_dia=ocup,
            cantidad_viajes=res.total_vjs or 0
        )

    @staticmethod
    def get_route_performance(db: Session, **f):
        """Analítica de rendimiento por trayecto."""
        results = ViajesRepository.get_route_performance(db, **f)
        return [
            RoutePerformance(
                trayecto=f"{r.trayecto} {r.hora}" if r.hora else r.trayecto, 
                ocupacion_promedio=ViajesService._calculate_occupancy(r.boletos_totales or 0, r.asientos_totales or 0), 
                ventas_totales=r.ventas_totales or 0, 
                boletos_totales=int(r.boletos_totales or 0), 
                boletos_oficina=int(r.boletos_oficina or 0),
                boletos_ruta=int(r.boletos_ruta or 0),
                cantidad_viajes=r.cantidad_viajes or 0
            )
            for r in results
        ]

    @staticmethod
    def get_classification_performance(db: Session, **f):
        """Analítica de rendimiento por clasificación de servicio."""
        results = ViajesRepository.get_classification_performance(db, **f)
        return [
            ClassificationPerformance(
                clasificacion=r.clasificacion or "Sin Clasificación",
                ocupacion_promedio=ViajesService._calculate_occupancy(r.boletos_totales or 0, r.asientos_totales or 0),
                venta_boleteria=r.venta_boleteria or 0,
                venta_ruta=r.venta_ruta or 0,
                boletos_totales=int(r.boletos_totales or 0),
                cantidad_viajes=r.cantidad_viajes or 0
            )
            for r in results
        ]

    @staticmethod
    def get_daily_performance(db: Session, **f):
        """Analítica de rendimiento por día de la semana."""
        results = ViajesRepository.get_daily_performance(db, **f)
        return [
            {
                "dia_semana": r.dia_semana or "SIN DÍA",
                "venta_boleteria_avg": round(float(r.venta_boleteria_avg or 0), 2),
                "venta_ruta_avg": round(float(r.venta_ruta_avg or 0), 2),
                "ocupacion_avg": ViajesService._calculate_occupancy(r.suma_boletos or 0, r.suma_asientos or 0),
                "cantidad_viajes": r.cantidad_viajes
            }
            for r in results
        ]

    @staticmethod
    def get_sales_distribution(db: Session, **f):
        """Distribución de ventas (Boletería vs Ruta)."""
        results = ViajesRepository.get_sales_distribution(db, **f)
        data = []
        for r in results:
            v_ruta = r.venta_ruta or 0
            v_total = (r.venta_boleteria or 0) + v_ruta
            porc = (v_ruta / v_total * 100) if v_total > 0 else 0
            data.append(SalesDistribution(
                trayecto=r.trayecto or "Sin Trayecto", 
                venta_boleteria=r.venta_boleteria or 0, 
                venta_ruta=r.venta_ruta or 0, 
                boletos_boleteria=int(r.boletos_boleteria or 0), 
                boletos_ruta=int(r.boletos_ruta or 0), 
                porcentaje_venta_ruta=round(porc, 2)
            ))
        return data

    @staticmethod
    def get_dynamic_catalogs(db: Session, **f):
        """Catálogos dinámicos para filtros basados en los datos actuales."""
        return ViajesRepository.get_dynamic_catalogs(db, **f)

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
    ) -> PasajesContactosResponse:
        """Retorna pasajes reales filtrados por el dashboard."""
        boletos = ViajesRepository.get_pasajes_contactos(
            db,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            dia_semana=dia_semana,
            clasificacion=clasificacion,
            trayecto=trayecto,
            conductor=conductor,
            n_bus=n_bus,
            hora_salida=hora_salida,
            ruta=ruta,
            fechas=fechas
        )
        return PasajesContactosResponse(total=len(boletos), boletos=boletos)

    @staticmethod
    def get_pasajes_contactos_count(db: Session, **f) -> dict:
        return {"total": ViajesRepository.get_pasajes_contactos_count(db, **f)}

    @staticmethod
    def get_multi_dashboard_data(db: Session, page: int = 1, limit: int = 100, threshold: float = 30.0, **f) -> ViajesDashboardFull:
        """Orquesta todos los datos necesarios para el dashboard principal en paralelo."""
        
        def run_in_new_session(func, *args, **kwargs):
            # Creamos una sesión nueva para cada hilo para evitar problemas de concurrencia
            session = SessionLocal()
            try:
                return func(session, *args, **kwargs)
            finally:
                session.close()

        with ThreadPoolExecutor(max_workers=8) as executor:
            # Lanzamos todas las consultas en paralelo
            future_viajes = executor.submit(run_in_new_session, ViajesService.get_viajes, page=page, limit=limit, **f)
            future_stats = executor.submit(run_in_new_session, ViajesService.get_stats_summary, **f)
            future_route = executor.submit(run_in_new_session, ViajesService.get_route_performance, **f)
            future_class = executor.submit(run_in_new_session, ViajesService.get_classification_performance, **f)
            future_dist = executor.submit(run_in_new_session, ViajesService.get_sales_distribution, **f)
            future_low = executor.submit(run_in_new_session, ViajesService.get_low_occupancy, threshold=threshold, **f)
            future_cat = executor.submit(run_in_new_session, ViajesService.get_dynamic_catalogs, **f)
            future_daily = executor.submit(run_in_new_session, ViajesRepository.get_daily_performance, **f)

            # Esperamos y recolectamos resultados
            viajes_res = future_viajes.result()
            stats = future_stats.result()
            route_analytics = future_route.result()
            classification_analytics = future_class.result()
            sales_distribution = future_dist.result()
            low_occupancy_data = future_low.result()
            catalogs = future_cat.result()
            daily_raw = future_daily.result()

        return ViajesDashboardFull(
            viajes=viajes_res.data,
            total_viajes=viajes_res.total,
            stats=stats,
            route_analytics=route_analytics,
            classification_analytics=classification_analytics,
            sales_distribution=sales_distribution,
            low_occupancy=low_occupancy_data,
            catalogs=catalogs,
            daily_performance=[
                {
                    "dia_semana": d.dia_semana or "SIN DÍA",
                    "venta_boleteria_avg": round(float(d.venta_boleteria_avg or 0), 2),
                    "venta_ruta_avg": round(float(d.venta_ruta_avg or 0), 2),
                    "ocupacion_avg": ViajesService._calculate_occupancy(d.suma_boletos or 0, d.suma_asientos or 0),
                    "cantidad_viajes": d.cantidad_viajes
                }
                for d in daily_raw
            ]
        )

    @staticmethod
    def get_low_occupancy(db: Session, threshold: float, **f):
        """Retorna viajes con ocupación menor al umbral especificado."""
        return ViajesRepository.get_low_occupancy(db, threshold, **f)

    @staticmethod
    def get_stats_especiales_blanco(db: Session, fecha_inicio: Optional[date] = None, fecha_fin: Optional[date] = None) -> ViajeSummary:
        """Resumen general de estadísticas de viajes Especiales y En Blanco (Boletos, Ventas, Ocupación)."""
        res = ViajesRepository.get_stats_especiales_blanco(db, fecha_inicio, fecha_fin)
        if not res or not res.total_vjs:
            return ViajeSummary(
                total_boletos=0,
                total_venta_boleteria=0.0,
                total_venta_ruta=0.0,
                total_venta_general=0.0,
                ocupacion_promedio_dia=0.0,
                cantidad_viajes=0
            )
        
        return ViajeSummary(
            total_boletos=int(res.total_boletos or 0),
            total_venta_boleteria=res.total_venta_boleteria or 0.0,
            total_venta_ruta=res.total_venta_ruta or 0.0,
            total_venta_general=(res.total_venta_boleteria or 0.0) + (res.total_venta_ruta or 0.0),
            ocupacion_promedio_dia=0.0,  # No aplica ocupación para viajes especiales/privados
            cantidad_viajes=res.total_vjs or 0
        )

    @staticmethod
    def get_viajes_especiales_blanco(db: Session, fecha_inicio: Optional[date] = None, fecha_fin: Optional[date] = None) -> List[ViajeRead]:
        """Retorna el listado de viajes Especiales y En Blanco (clasificación None/vacía) con ventas mayores a 0."""
        return ViajesRepository.get_viajes_especiales_blanco(db, fecha_inicio, fecha_fin)
