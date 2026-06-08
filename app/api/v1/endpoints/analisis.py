from datetime import datetime
from typing import Optional
from sqlalchemy import func, text
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends

# Ajusta esta importación a donde tengas tu función get_db
from app.db.session import get_db 

from app.db.models import BoletoModel, ViajeModel, CalificacionModel, ReclamoModel
from app.schemas.estadisticas import ResumenGeneral

router = APIRouter()

@router.get("/resumen-ejecutivo", response_model=ResumenGeneral)
def obtener_resumen_ejecutivo(db: Session = Depends(get_db)):
    # 1. Fechas (Formato Chile DD/MM/AAAA para tu SQLite)
    hoy_str = datetime.now().strftime("%d/%m/%Y")
    mes_actual_str = datetime.now().strftime("/%m/%Y")

    # 2. Cálculos de Puntuación
    # Usamos 'promedio_total' para evitar el error de la palabra 'global'
    stats = db.query(
        func.avg(CalificacionModel.total_puntuacion).label("promedio_total"),
        func.avg(CalificacionModel.limpieza).label("limpieza"),
        func.avg(CalificacionModel.puntualidad).label("puntualidad"),
        func.avg(CalificacionModel.servicio).label("servicio"),
        func.avg(CalificacionModel.calidad).label("calidad")
    ).first()

    # 3. Conteos Temporales
    total_h = db.query(BoletoModel).count()
    
    total_hoy = db.query(BoletoModel).join(ViajeModel).filter(
        ViajeModel.fecha_salida == hoy_str
    ).count()
    
    total_mes = db.query(BoletoModel).join(ViajeModel).filter(
        ViajeModel.fecha_salida.contains(mes_actual_str)
    ).count()

    # 4. Reclamos Pendientes
    pendientes = db.query(ReclamoModel).filter(ReclamoModel.contactado == False).count()

    # 5. Retorno limpio y cerrado
    return {
        "total_historico": total_h,
        "total_mes": total_mes,
        "total_hoy": total_hoy,
        "promedio_global": round(stats.promedio_total or 0, 2),
        "desglose_promedios": {
            "limpieza": round(stats.limpieza or 0, 2),
            "puntualidad": round(stats.puntualidad or 0, 2),
            "servicio": round(stats.servicio or 0, 2),
            "calidad": round(stats.calidad or 0, 2)
        },
        "reclamos_pendientes": pendientes
    }

@router.get("/operaciones-rural")
def obtener_estadisticas_operaciones_rural(
    fecha_inicio: Optional[str] = None,
    fecha_fin: Optional[str] = None,
    hora_inicio: Optional[str] = None,
    hora_fin: Optional[str] = None,
    empresa: Optional[str] = "Igi Llaima Rural",
    db: Session = Depends(get_db)
):
    """
    Retorna analíticas consolidadas de ventas y boletos agrupados desde raw.pasajes 
    para alimentar de forma directa el Dashboard de Operaciones Rurales.
    """
    # 1. Resolver filtros de fecha por defecto (mes actual si no vienen definidos)
    if not fecha_inicio:
        fecha_inicio = datetime.now().strftime("%Y-%m-01")
    if not fecha_fin:
        fecha_fin = datetime.now().strftime("%Y-%m-%d")

    # Mapeo de empresa "ALL" a None para desactivar filtro en SQL
    empresa_filtro = None if empresa == "ALL" else empresa

    # Normalizar horas vacías a None
    h_ini_filtro = None if not hora_inicio or hora_inicio.strip() == "" else hora_inicio.strip()
    h_fin_filtro = None if not hora_fin or hora_fin.strip() == "" else hora_fin.strip()

    params = {
        "fecha_ini": fecha_inicio,
        "fecha_fin": fecha_fin,
        "hora_ini": h_ini_filtro,
        "hora_fin": h_fin_filtro,
        "empresa": empresa_filtro
    }

    # Calcular rango de los últimos 12 meses (rolling) para la consulta mensual (Query 3)
    try:
        dt_fin = datetime.strptime(fecha_fin, "%Y-%m-%d")
    except Exception:
        dt_fin = datetime.now()

    # mes_actual_val representa el mes actual medido en número de meses desde el año 0
    mes_actual_val = dt_fin.year * 12 + (dt_fin.month - 1)
    # mes_inicio_val representa 11 meses atrás (para tener un total de 12 meses incluyendo el actual)
    mes_inicio_val = mes_actual_val - 11

    anio_ini_mes = mes_inicio_val // 12
    mes_ini_mes = (mes_inicio_val % 12) + 1

    fecha_ini_mensual = f"{anio_ini_mes}-{mes_ini_mes:02d}-01"
    fecha_fin_mensual = fecha_fin

    params_mensual = {
        "fecha_ini": fecha_ini_mensual,
        "fecha_fin": fecha_fin_mensual,
        "hora_ini": h_ini_filtro,
        "hora_fin": h_fin_filtro,
        "empresa": empresa_filtro
    }

    # Query 1: KPIs
    kpi_query = text("""
        SELECT 
            COALESCE(SUM(valor_venta_equivalente), 0) as total_ventas,
            COUNT(*) as total_boletos
        FROM raw.pasajes
        WHERE estado = 'VEN'
          AND fecha_venta >= CAST(:fecha_ini AS timestamp)
          AND fecha_venta <= CAST(:fecha_fin AS timestamp) + interval '1 day' - interval '1 second'
          AND (:hora_ini IS NULL OR TO_CHAR(fecha_venta, 'HH24:MI') >= :hora_ini)
          AND (:hora_fin IS NULL OR TO_CHAR(fecha_venta, 'HH24:MI') <= :hora_fin)
          AND (:empresa IS NULL OR empresa = :empresa)
    """)
    kpi_res = db.execute(kpi_query, params).first()

    # Query 2: Origen
    origen_query = text("""
        SELECT 
            UPPER(TRIM(origen)) as origen,
            COALESCE(SUM(valor_venta_equivalente), 0) as ventas,
            COUNT(*) as boletos
        FROM raw.pasajes
        WHERE estado = 'VEN'
          AND fecha_venta >= CAST(:fecha_ini AS timestamp)
          AND fecha_venta <= CAST(:fecha_fin AS timestamp) + interval '1 day' - interval '1 second'
          AND (:hora_ini IS NULL OR TO_CHAR(fecha_venta, 'HH24:MI') >= :hora_ini)
          AND (:hora_fin IS NULL OR TO_CHAR(fecha_venta, 'HH24:MI') <= :hora_fin)
          AND (:empresa IS NULL OR empresa = :empresa)
        GROUP BY UPPER(TRIM(origen))
        ORDER BY ventas DESC
    """)
    origen_rows = db.execute(origen_query, params).fetchall()
    origenes = [{"origen": r.origen, "ventas": float(r.ventas), "boletos": r.boletos} for r in origen_rows]

    # Query 3: Mensual
    mes_query = text("""
        SELECT 
            TO_CHAR(fecha_venta, 'YYYY-MM') as mes,
            COALESCE(SUM(valor_venta_equivalente), 0) as ventas,
            COUNT(*) as boletos
        FROM raw.pasajes
        WHERE estado = 'VEN'
          AND fecha_venta >= CAST(:fecha_ini AS timestamp)
          AND fecha_venta <= CAST(:fecha_fin AS timestamp) + interval '1 day' - interval '1 second'
          AND (:hora_ini IS NULL OR TO_CHAR(fecha_venta, 'HH24:MI') >= :hora_ini)
          AND (:hora_fin IS NULL OR TO_CHAR(fecha_venta, 'HH24:MI') <= :hora_fin)
          AND (:empresa IS NULL OR empresa = :empresa)
        GROUP BY TO_CHAR(fecha_venta, 'YYYY-MM')
        ORDER BY mes ASC
    """)
    mes_rows = db.execute(mes_query, params_mensual).fetchall()
    
    # Pre-populado de los últimos 12 meses móviles (rolling) para garantizar un eje completo de 12 meses
    mensual_map = {}
    for m_val in range(mes_inicio_val, mes_actual_val + 1):
        y = m_val // 12
        m = (m_val % 12) + 1
        mes_str = f"{y}-{m:02d}"
        mensual_map[mes_str] = {"mes": mes_str, "ventas": 0.0, "boletos": 0}
            
    for r in mes_rows:
        mes_key = r.mes
        if mes_key in mensual_map:
            mensual_map[mes_key]["ventas"] = float(r.ventas)
            mensual_map[mes_key]["boletos"] = r.boletos
            
    mensual = [mensual_map[k] for k in sorted(mensual_map.keys())]


    # Query 4: Jornadas
    jornada_query = text("""
        SELECT 
            CASE 
                WHEN EXTRACT(HOUR FROM fecha_venta) BETWEEN 0 AND 11 THEN 'Mañana (00-11)'
                WHEN EXTRACT(HOUR FROM fecha_venta) BETWEEN 12 AND 17 THEN 'Tarde (12-17)'
                ELSE 'Noche (18-23)'
            END as jornada,
            COALESCE(SUM(valor_venta_equivalente), 0) as ventas,
            COUNT(*) as boletos
        FROM raw.pasajes
        WHERE estado = 'VEN'
          AND fecha_venta >= CAST(:fecha_ini AS timestamp)
          AND fecha_venta <= CAST(:fecha_fin AS timestamp) + interval '1 day' - interval '1 second'
          AND (:hora_ini IS NULL OR TO_CHAR(fecha_venta, 'HH24:MI') >= :hora_ini)
          AND (:hora_fin IS NULL OR TO_CHAR(fecha_venta, 'HH24:MI') <= :hora_fin)
          AND (:empresa IS NULL OR empresa = :empresa)
        GROUP BY 
            CASE 
                WHEN EXTRACT(HOUR FROM fecha_venta) BETWEEN 0 AND 11 THEN 'Mañana (00-11)'
                WHEN EXTRACT(HOUR FROM fecha_venta) BETWEEN 12 AND 17 THEN 'Tarde (12-17)'
                ELSE 'Noche (18-23)'
            END
    """)
    jornada_rows = db.execute(jornada_query, params).fetchall()
    jornadas = [{"jornada": r.jornada, "ventas": float(r.ventas), "boletos": r.boletos} for r in jornada_rows]

    # Query 5: Matriz Rutas vs Agencias
    matriz_query = text("""
        SELECT 
            UPPER(TRIM(ruta)) as ruta,
            UPPER(TRIM(pasaje_agencia)) as agencia,
            UPPER(TRIM(origen)) as origen,
            COALESCE(SUM(valor_venta_equivalente), 0) as ventas
        FROM raw.pasajes
        WHERE estado = 'VEN'
          AND fecha_venta >= CAST(:fecha_ini AS timestamp)
          AND fecha_venta <= CAST(:fecha_fin AS timestamp) + interval '1 day' - interval '1 second'
          AND (:hora_ini IS NULL OR TO_CHAR(fecha_venta, 'HH24:MI') >= :hora_ini)
          AND (:hora_fin IS NULL OR TO_CHAR(fecha_venta, 'HH24:MI') <= :hora_fin)
          AND (:empresa IS NULL OR empresa = :empresa)
        GROUP BY UPPER(TRIM(ruta)), UPPER(TRIM(pasaje_agencia)), UPPER(TRIM(origen))
        ORDER BY ruta, ventas DESC
    """)
    matriz_rows = db.execute(matriz_query, params).fetchall()
    matriz = [{"ruta": r.ruta, "agencia": r.agencia, "origen": r.origen, "ventas": float(r.ventas)} for r in matriz_rows]

    # Query 6: Catálogos únicos de Filtros
    catalogos_query = text("""
        SELECT 
            ARRAY_REMOVE(ARRAY_AGG(DISTINCT UPPER(TRIM(ruta))), NULL) as rutas,
            ARRAY_REMOVE(ARRAY_AGG(DISTINCT UPPER(TRIM(pasaje_agencia))), NULL) as agencias,
            ARRAY_REMOVE(ARRAY_AGG(DISTINCT UPPER(TRIM(origen))), NULL) as origenes
        FROM raw.pasajes
        WHERE estado = 'VEN'
          AND fecha_venta >= CAST(:fecha_ini AS timestamp)
          AND fecha_venta <= CAST(:fecha_fin AS timestamp) + interval '1 day' - interval '1 second'
          AND (:hora_ini IS NULL OR TO_CHAR(fecha_venta, 'HH24:MI') >= :hora_ini)
          AND (:hora_fin IS NULL OR TO_CHAR(fecha_venta, 'HH24:MI') <= :hora_fin)
          AND (:empresa IS NULL OR empresa = :empresa)
    """)
    cat_res = db.execute(catalogos_query, params).first()

    return {
        "kpis": {
            "total_ventas": float(kpi_res.total_ventas),
            "total_boletos": kpi_res.total_boletos
        },
        "origen": origenes,
        "evolucion_mensual": mensual,
        "jornadas": jornadas,
        "matriz_ruta_agencia": matriz,
        "catalogos": {
            "rutas": cat_res.rutas or [],
            "agencias": cat_res.agencias or [],
            "origenes": cat_res.origenes or []
        }
    }