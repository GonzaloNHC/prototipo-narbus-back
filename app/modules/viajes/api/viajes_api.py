from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional, List

from app.core.deps import get_db, check_role
from app.modules.gestion_usuario.models.rol import Role
from app.modules.viajes.controller.viajes_controller import ViajesController
from app.modules.viajes.schemas.viajes_schema import ViajeRead, ViajeSummary, SalesDistribution, RoutePerformance, ClassificationPerformance, ViajesListResponse, ViajesDashboardFull, DailyPerformance, PasajesContactosResponse

router = APIRouter(
    prefix="/viajes", 
    tags=["Viajes"],
    dependencies=[Depends(check_role([Role.ADMIN, Role.ANALISTA_FLOTA]))]
)

@router.get("/stats/summary", response_model=ViajeSummary)
def get_stats_summary(
    fecha_inicio: Optional[date] = Query(None, description="Fecha de inicio (YYYY-MM-DD)"),
    fecha_fin: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD)"),
    dia_semana: Optional[str] = Query(None),
    clasificacion: Optional[str] = Query(None),
    trayecto: Optional[List[str]] = Query(None),
    n_bus: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    hora_salida: Optional[List[str]] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    fechas: Optional[List[date]] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Retorna totales agregados: boletos, ventas y ocupación promedio.
    """
    return ViajesController.get_stats_summary(db, fecha_inicio, fecha_fin, dia_semana, clasificacion, trayecto, n_bus, conductor, hora_salida, ruta, fechas)

@router.get("/pasajes/contactos", response_model=PasajesContactosResponse)
def get_pasajes_contactos(
    fecha_inicio: Optional[date] = Query(None, description="Fecha de inicio (YYYY-MM-DD). Si se omite, trae todos los datos"),
    fecha_fin: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD). Si se omite, usa fecha_inicio"),
    dia_semana: Optional[str] = Query(None),
    clasificacion: Optional[str] = Query(None),
    trayecto: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    n_bus: Optional[List[str]] = Query(None),
    hora_salida: Optional[List[str]] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    fechas: Optional[List[date]] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Retorna pasajes de raw.pasajes asociados a los filtros del dashboard.
    Si no se envian fechas, retorna todos los datos disponibles.
    """
    return ViajesController.get_pasajes_contactos(
        db,
        fecha_inicio,
        fecha_fin,
        dia_semana,
        clasificacion,
        trayecto,
        conductor,
        n_bus,
        hora_salida,
        ruta,
        fechas
    )

@router.get("/pasajes/contactos/count")
def get_pasajes_contactos_count(
    fecha_inicio: Optional[date] = Query(None, description="Fecha de inicio (YYYY-MM-DD). Si se omite, trae todos los datos"),
    fecha_fin: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD). Si se omite, usa fecha_inicio"),
    dia_semana: Optional[str] = Query(None),
    clasificacion: Optional[str] = Query(None),
    trayecto: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    n_bus: Optional[List[str]] = Query(None),
    hora_salida: Optional[List[str]] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    fechas: Optional[List[date]] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Retorna solo la cantidad de pasajes que encontraria el export.
    """
    return ViajesController.get_pasajes_contactos_count(
        db,
        fecha_inicio,
        fecha_fin,
        dia_semana,
        clasificacion,
        trayecto,
        conductor,
        n_bus,
        hora_salida,
        ruta,
        fechas
    )

@router.get("/", response_model=ViajesListResponse)
def get_viajes(
    page: int = Query(1, ge=1),
    limit: int = Query(100, ge=1, le=100000),
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    dia_semana: Optional[str] = Query(None),
    clasificacion: Optional[str] = Query(None),
    n_bus: Optional[List[str]] = Query(None),
    trayecto: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    hora_salida: Optional[List[str]] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    fechas: Optional[List[date]] = Query(None),
    lightweight: bool = Query(False, description="Evita joins y calculos costosos para acelerar la respuesta"),
    db: Session = Depends(get_db)
):
    """
    Retorna el listado paginado de viajes con filtros.
    """
    return ViajesController.get_viajes(
        db, page, limit, fecha_inicio, fecha_fin, 
        dia_semana=dia_semana, clasificacion=clasificacion, 
        n_bus=n_bus, trayecto=trayecto, conductor=conductor,
        hora_salida=hora_salida, ruta=ruta, fechas=fechas,
        lightweight=lightweight
    )

@router.get("/sales/distribution", response_model=List[SalesDistribution])
def get_sales_distribution(
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    dia_semana: Optional[str] = Query(None),
    clasificacion: Optional[str] = Query(None),
    n_bus: Optional[List[str]] = Query(None),
    trayecto: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    hora_salida: Optional[List[str]] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    fechas: Optional[List[date]] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Compara venta boletería vs venta ruta por trayecto.
    """
    return ViajesController.get_sales_distribution(db, fecha_inicio, fecha_fin, dia_semana, clasificacion, n_bus, trayecto, conductor, hora_salida, ruta, fechas)

@router.get("/analytics/routes", response_model=List[RoutePerformance])
def get_route_performance(
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    dia_semana: Optional[str] = Query(None),
    clasificacion: Optional[str] = Query(None),
    n_bus: Optional[List[str]] = Query(None),
    trayecto: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    hora_salida: Optional[List[str]] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    fechas: Optional[List[date]] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Agrupa los datos por trayecto, retornando ocupación promedio y ventas totales.
    """
    return ViajesController.get_route_performance(db, fecha_inicio, fecha_fin, dia_semana, clasificacion, n_bus, trayecto, conductor, hora_salida, ruta, fechas)

@router.get("/analytics/classifications", response_model=List[ClassificationPerformance])
def get_classification_performance(
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    dia_semana: Optional[str] = Query(None),
    clasificacion: Optional[str] = Query(None),
    n_bus: Optional[List[str]] = Query(None),
    trayecto: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    hora_salida: Optional[List[str]] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    fechas: Optional[List[date]] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Agrupa los datos por clasificación de ruta, retornando ocupación promedio y ventas totales.
    """
    return ViajesController.get_classification_performance(db, fecha_inicio, fecha_fin, dia_semana, clasificacion, n_bus, trayecto, conductor, hora_salida, ruta, fechas)

@router.get("/analytics/daily", response_model=List[DailyPerformance])
def get_daily_performance(
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    dia_semana: Optional[str] = Query(None),
    clasificacion: Optional[str] = Query(None),
    n_bus: Optional[List[str]] = Query(None),
    trayecto: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    hora_salida: Optional[List[str]] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    fechas: Optional[List[date]] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Retorna el rendimiento promedio por día de la semana.
    """
    return ViajesController.get_daily_performance(db, fecha_inicio, fecha_fin, dia_semana, clasificacion, n_bus, trayecto, conductor, hora_salida, ruta, fechas)

@router.get("/dashboard/full", response_model=ViajesDashboardFull)
def get_dashboard_full(
    page: int = Query(1, ge=1),
    limit: int = Query(100, ge=1, le=100000),
    threshold: float = Query(30.0),
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    dia_semana: Optional[str] = Query(None),
    clasificacion: Optional[str] = Query(None),
    n_bus: Optional[List[str]] = Query(None),
    trayecto: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    hora_salida: Optional[List[str]] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    fechas: Optional[List[date]] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Retorna toda la información del dashboard en una sola consulta consolidada.
    """
    return ViajesController.get_multi_dashboard(db, page, limit, threshold, fecha_inicio, fecha_fin, dia_semana, clasificacion, n_bus, trayecto, conductor, hora_salida, ruta, fechas)

@router.get("/catalogs/dynamic")
def get_dynamic_catalogs(
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    dia_semana: Optional[str] = Query(None),
    clasificacion: Optional[str] = Query(None),
    n_bus: Optional[List[str]] = Query(None),
    trayecto: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    hora_salida: Optional[List[str]] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    fechas: Optional[List[date]] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Retorna opciones de filtro disponibles basadas en la selección actual (cascada).
    """
    return ViajesController.get_dynamic_catalogs(db, fecha_inicio, fecha_fin, dia_semana, clasificacion, n_bus, trayecto, conductor, hora_salida, ruta, fechas)

@router.get("/alerts/low-occupancy", response_model=List[ViajeRead])
def get_low_occupancy(
    threshold: float = Query(30.0, description="Umbral de ocupación crítica (ej. 30 para < 30%)"),
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    dia_semana: Optional[str] = Query(None),
    clasificacion: Optional[str] = Query(None),
    n_bus: Optional[List[str]] = Query(None),
    trayecto: Optional[List[str]] = Query(None),
    conductor: Optional[List[str]] = Query(None),
    hora_salida: Optional[List[str]] = Query(None),
    ruta: Optional[List[str]] = Query(None),
    fechas: Optional[List[date]] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Retorna los viajes donde la ocupación está por debajo del umbral especificado.
    """
    return ViajesController.get_low_occupancy(db, threshold, fecha_inicio=fecha_inicio, fecha_fin=fecha_fin, dia_semana=dia_semana, clasificacion=clasificacion, n_bus=n_bus, trayecto=trayecto, conductor=conductor, hora_salida=hora_salida, ruta=ruta, fechas=fechas)

@router.get("/stats/especiales-blanco", response_model=ViajeSummary)
def get_stats_especiales_blanco(
    fecha_inicio: Optional[date] = Query(None, description="Fecha de inicio (YYYY-MM-DD)"),
    fecha_fin: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    Retorna el resumen de ventas y boletos para viajes Especiales y En Blanco (None).
    """
    return ViajesController.get_stats_especiales_blanco(db, fecha_inicio=fecha_inicio, fecha_fin=fecha_fin)

@router.get("/especiales-blanco", response_model=List[ViajeRead])
def get_viajes_especiales_blanco(
    fecha_inicio: Optional[date] = Query(None, description="Fecha de inicio (YYYY-MM-DD)"),
    fecha_fin: Optional[date] = Query(None, description="Fecha de fin (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    Retorna la lista de viajes Especiales y En Blanco (None) en un rango de fechas.
    """
    return ViajesController.get_viajes_especiales_blanco(db, fecha_inicio=fecha_inicio, fecha_fin=fecha_fin)
