from sqlalchemy.orm import Session, aliased, Query
from sqlalchemy import func, cast, Date, and_, Integer, Float, String, or_, case, text
from app.modules.viajes.models.viajes_model import ViajesModel
from app.modules.viajes.models.entidades_model import ConductoresModel, BusesModel, ViajeMaestroModel
from app.modules.petroleo.models.ruta_model import RutaModel
from datetime import date
from typing import Optional, List, Dict, Any

class ViajesRepository:
    @staticmethod
    def _clean_numeric(col):
        """Convierte strings con basura a Float, de forma robusta e inteligente."""
        s_col = cast(col, String)
        
        # Caso 1: Tiene tanto punto como coma (ej: 1.234,56) -> Quitar puntos, cambiar coma por punto
        both_case = func.regexp_replace(
            func.replace(func.replace(s_col, '.', ''), ',', '.'),
            '[^0-9.]', '', 'g'
        )
        
        # Caso 2: Tiene solo coma (ej: 1234,56) -> Cambiar coma por punto
        comma_case = func.regexp_replace(
            func.replace(s_col, ',', '.'),
            '[^0-9.]', '', 'g'
        )
        
        # Caso 3: Resto (ej: 1234.56 o 1234) -> Mantener puntos decimales intactos, solo limpiar basura
        default_case = func.regexp_replace(s_col, '[^0-9.]', '', 'g')
        
        clean_str = case(
            (and_(s_col.like('%,%'), s_col.like('%.%')), both_case),
            (s_col.like('%,%'), comma_case),
            else_=default_case
        )
        
        return cast(func.nullif(clean_str, ''), Float)

    @staticmethod
    def _passengers_expr():
        return func.coalesce(ViajesRepository._clean_numeric(ViajesModel.boletos), 0)

    @staticmethod
    def _clean_numeric_val(val: Any) -> float:
        """Versión Python de _clean_numeric para procesar valores ya recuperados."""
        if val is None: return 0.0
        if isinstance(val, (int, float)): return float(val)
        import re
        # Reemplazar coma por punto para soporte decimal
        s = str(val).replace(',', '.')
        clean_str = re.sub(r'[^0-9.]', '', s)
        try:
            return float(clean_str) if clean_str else 0.0
        except ValueError:
            return 0.0

    @staticmethod
    def _total_passengers(row: ViajesModel) -> float:
        return ViajesRepository._clean_numeric_val(row.boletos)

    @staticmethod
    def _apply_occupancy(row: ViajesModel) -> None:
        # Formatear el trayecto con origen - destino si existen para consistencia
        if row.origen and row.destino:
            row.trayecto = f"{row.origen} - {row.destino}".upper()
        elif not row.trayecto:
            row.trayecto = (row.nombre or "RUTA DESCONOCIDA").upper()

        pax = ViajesRepository._total_passengers(row)
        seats = ViajesRepository._clean_numeric_val(row.cant_asientos)
        if pax == 0 or seats == 0:
            row.ocupacion = "0.00%"
            row.ocupacion_decimal = 0.0
            return

        occ = (pax / seats) * 100
        row.ocupacion = f"{round(occ, 2)}%"
        row.ocupacion_decimal = round(occ / 100, 4)

    @staticmethod
    def _normalize_day_name(d: str) -> str:
        """Normaliza el nombre del día para ordenamiento y comparación."""
        if not d: return ""
        return str(d).upper().replace("Á", "A").replace("É", "E").replace("Í", "I").replace("Ó", "O").replace("Ú", "U")

    @staticmethod
    def _get_day_order(d: str) -> int:
        """Retorna el peso numérico de un día para ordenamiento cronológico."""
        norm = ViajesRepository._normalize_day_name(d)
        orden = {"LUNES": 1, "MARTES": 2, "MIERCOLES": 3, "JUEVES": 4, "VIERNES": 5, "SABADO": 6, "DOMINGO": 7}
        return orden.get(norm, 99)

    @staticmethod
    def _get_dynamic_clasificacion():
        """Retorna una expresión SQL CASE que asigna clasificación dinámica si es NULL o vacía."""
        s_name = func.upper(ViajesModel.nombre)
        return case(
            (
                and_(
                    or_(ViajesModel.clasificacion.is_(None), ViajesModel.clasificacion == ""),
                    or_(
                        s_name.like('%STGO%'),
                        s_name.like('%SANTIAGO%'),
                        s_name.like('%MELI%'),
                        s_name.like('%MELIPEUCO%')
                    )
                ),
                cast("SANTIAGO", String)
            ),
            (
                and_(
                    or_(ViajesModel.clasificacion.is_(None), ViajesModel.clasificacion == ""),
                    or_(
                        s_name.like('%CAÑETE%'),
                        s_name.like('%RURAL%')
                    )
                ),
                cast("RURAL", String)
            ),
            else_=ViajesModel.clasificacion
        )

    @staticmethod
    def _apply_filters(query: Query, db: Session, **f) -> Query:
        # Filtros globales de negocio:
        # 1. Excluir viajes con venta 0 (no representativos para ocupación)
        venta_limpia = ViajesRepository._clean_numeric(ViajesModel.venta)
        pasajes_limpios = ViajesRepository._passengers_expr()
        asientos_limpios = ViajesRepository._clean_numeric(ViajesModel.cant_asientos)
        query = query.filter(
            venta_limpia != 0,
            pasajes_limpios > 0,
            asientos_limpios > 0,
        )

        # 2. Excluir servicios especiales por clasificación o nombre específico
        query = query.filter(
            or_(ViajesModel.nombre.is_(None), ~ViajesModel.nombre.ilike('%VIAJE ESPECIAL%'))
        )

        if f.get("fecha_inicio"): query = query.filter(cast(ViajesModel.fecha_salida, Date) >= f["fecha_inicio"])
        if f.get("fecha_fin"): query = query.filter(cast(ViajesModel.fecha_salida, Date) <= f["fecha_fin"])
        if f.get("dia_semana"): query = query.filter(ViajesModel.dia_semana == f["dia_semana"])
        
        if f.get("clasificacion"):
            dyn_clasif = ViajesRepository._get_dynamic_clasificacion()
            if f["clasificacion"] == "RURAL":
                # Si es RURAL, incluimos los que digan RURAL o los que estén en la tabla rutas como RURAL
                rural_routes_subquery = db.query(RutaModel.nombre).filter(
                    or_(
                        RutaModel.clasificacion == "RURAL",
                        RutaModel.tipo_ruta == "RURAL"
                    )
                ).subquery()
                
                query = query.filter(
                    or_(
                        dyn_clasif == "RURAL",
                        ViajesModel.nombre.in_(rural_routes_subquery)
                    )
                )
            else:
                query = query.filter(dyn_clasif == f["clasificacion"])
        
        if f.get("trayecto"):
            trayectos = f["trayecto"]
            if isinstance(trayectos, str): trayectos = [trayectos]
            trayecto_filters = []
            # Misma lógica híbrida que en la agrupación para que el filtro sea consistente
            hybrid_trayecto = func.upper(func.coalesce(
                ViajesModel.trayecto, 
                func.concat(func.coalesce(ViajesModel.origen, ''), '-', func.coalesce(ViajesModel.destino, '')),
                ViajesModel.nombre
            ))
            for t in trayectos:
                t_clean = t.upper().strip()
                t_compact = t_clean.replace(" - ", "-").replace(" -", "-").replace("- ", "-")
                
                parts = [p.strip() for p in t_clean.split("-") if p.strip()]
                if len(parts) == 2:
                    p1, p2 = parts[0], parts[1]
                    conds = [
                        and_(func.upper(ViajesModel.origen).ilike(f"%{p1}%"), func.upper(ViajesModel.destino).ilike(f"%{p2}%")),
                        hybrid_trayecto.ilike(f"%{t_clean}%"),
                        hybrid_trayecto.ilike(f"%{t_compact}%")
                    ]
                else:
                    conds = [
                        hybrid_trayecto.ilike(f"%{t_clean}%"),
                        hybrid_trayecto.ilike(f"%{t_compact}%"),
                        func.upper(ViajesModel.origen).ilike(f"%{t_clean}%"),
                        func.upper(ViajesModel.destino).ilike(f"%{t_clean}%")
                    ]
                trayecto_filters.append(or_(*conds))
            if trayecto_filters:
                query = query.filter(or_(*trayecto_filters))

        if f.get("ruta"):
            rutas = f["ruta"]
            if isinstance(rutas, str): rutas = [rutas]
            ruta_filters = []
            for r in rutas:
                # La ruta es el nombre específico (ej: TEMUCO-LEBU 5:30)
                ruta_filters.append(ViajesModel.nombre == r)
            if ruta_filters:
                query = query.filter(or_(*ruta_filters))

        if f.get("n_bus"):
            buses = f["n_bus"]
            if isinstance(buses, str): buses = [buses]
            query = query.filter(ViajesModel.n_bus.in_(buses))

        if f.get("fechas"):
            fechas_list = f["fechas"]
            if isinstance(fechas_list, (date, str)): fechas_list = [fechas_list]
            query = query.filter(ViajesModel.fecha_salida.in_(fechas_list))

        if f.get("hora_salida"):
            horas = f["hora_salida"]
            if isinstance(horas, str): horas = [horas]
            query = query.filter(ViajesModel.hora_salida.in_(horas))

        if f.get("conductor"):
            conductors = f["conductor"]
            if isinstance(conductors, str): conductors = [conductors]
            
            bus_alias = aliased(BusesModel)
            maestro_alias = aliased(ViajeMaestroModel)
            cond_alias = aliased(ConductoresModel)
            
            # Usamos JOIN explícito con filtros para reducir el conjunto de datos lo antes posible
            query = query.join(bus_alias, func.trim(bus_alias.n_bus) == func.trim(ViajesModel.n_bus)
            ).join(maestro_alias, and_(
                maestro_alias.id_bus == bus_alias.id,
                maestro_alias.fecha_salida == ViajesModel.fecha_salida
            )).join(cond_alias, maestro_alias.id_conductor1 == cond_alias.id)
            
            full_name = func.concat(cond_alias.nombre, ' ', cond_alias.apellido)
            query = query.filter(full_name.in_(conductors))
        
        return query

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100, lightweight: bool = False, **f):
        if lightweight:
            query = db.query(ViajesModel)
            query = ViajesRepository._apply_filters(query, db, **f)
            total = query.count()
            results = query.order_by(ViajesModel.fecha_salida.desc()).offset(skip).limit(limit).all()
            
            data = []
            for row in results:
                row.nombre_conductor = None
                
                # Asignación dinámica de clasificación en Python
                if not row.clasificacion or row.clasificacion == "":
                    name_upper = (row.nombre or "").upper()
                    if any(x in name_upper for x in ['STGO', 'SANTIAGO', 'MELI', 'MELIPEUCO']):
                        row.clasificacion = "SANTIAGO"
                    elif any(x in name_upper for x in ['CAÑETE', 'RURAL']):
                        row.clasificacion = "RURAL"
                
                # Para lightweight, evitamos los cálculos numéricos caros de ocupación e ignoramos conductor
                ViajesRepository._apply_occupancy(row)
                data.append(row)
            return data, total

        query = db.query(
            ViajesModel,
            func.concat(ConductoresModel.nombre, ' ', ConductoresModel.apellido).label("nombre_conductor")
        ).outerjoin(BusesModel, func.trim(BusesModel.n_bus) == func.trim(ViajesModel.n_bus)
        ).outerjoin(ViajeMaestroModel, and_(
            ViajeMaestroModel.id_bus == BusesModel.id,
            ViajeMaestroModel.fecha_salida == ViajesModel.fecha_salida,
            func.substr(cast(ViajeMaestroModel.hora_salida, String), 1, 5) == func.substr(cast(ViajesModel.hora_salida, String), 1, 5)
        )).outerjoin(ConductoresModel, ConductoresModel.id == ViajeMaestroModel.id_conductor1)
        
        query = ViajesRepository._apply_filters(query, db, **f)
        total = query.count()
        results = query.order_by(ViajesModel.fecha_salida.desc()).offset(skip).limit(limit).all()
        
        data = []
        for row, nom_c in results:
            row.nombre_conductor = nom_c
            
            # Asignación dinámica de clasificación en Python
            if not row.clasificacion or row.clasificacion == "":
                name_upper = (row.nombre or "").upper()
                if any(x in name_upper for x in ['STGO', 'SANTIAGO', 'MELI', 'MELIPEUCO']):
                    row.clasificacion = "SANTIAGO"
                elif any(x in name_upper for x in ['CAÑETE', 'RURAL']):
                    row.clasificacion = "RURAL"
            
            # Recalcular ocupación al estilo Power BI (Solo Boletos / Asientos)
            # Ignoramos el cálculo de la vista que suma boletos_ruta
            ViajesRepository._apply_occupancy(row)

            data.append(row)
        return data, total

    @staticmethod
    def get_stats_summary(db: Session, **f):
        v_total = ViajesRepository._clean_numeric(ViajesModel.venta)
        v_ruta = ViajesRepository._clean_numeric(ViajesModel.ven_ruta)

        # Filtramos solo viajes con capacidad de asientos real para no sesgar el promedio
        asientos_limpios = ViajesRepository._clean_numeric(ViajesModel.cant_asientos)
        
        query = db.query(
            func.sum(ViajesRepository._passengers_expr()).label("total_boletos"),
            func.sum(v_total - v_ruta).label("total_venta_boleteria"),
            func.sum(v_ruta).label("total_venta_ruta"),
            func.sum(ViajesRepository._passengers_expr()).label("suma_boletos_totales"),
            func.sum(asientos_limpios).label("suma_asientos"),
            func.count(ViajesModel.n_bus).label("total_vjs")
        )
        
        query = ViajesRepository._apply_filters(query, db, **f)
        return query.first()

    @staticmethod
    def get_route_performance(db: Session, **f):
        # Priorizar "origen - destino" si existen para consistencia con los catálogos y evitar confusión de dirección
        trayecto_label = func.upper(
            case(
                (
                    and_(
                        ViajesModel.origen.isnot(None),
                        ViajesModel.origen != '',
                        ViajesModel.destino.isnot(None),
                        ViajesModel.destino != ''
                    ),
                    func.concat(ViajesModel.origen, ' - ', ViajesModel.destino)
                ),
                else_=func.coalesce(
                    ViajesModel.trayecto,
                    ViajesModel.nombre,
                    cast("RUTA DESCONOCIDA", String)
                )
            )
        )

        query = db.query(
            trayecto_label.label("trayecto"),
            func.sum(ViajesRepository._passengers_expr()).label("boletos_totales"),
            func.sum(ViajesRepository._clean_numeric(ViajesModel.cant_asientos)).label("asientos_totales"),
            func.sum(ViajesRepository._clean_numeric(ViajesModel.venta)).label("ventas_totales"),
            func.sum(
                func.coalesce(ViajesRepository._clean_numeric(ViajesModel.boletos), 0) - 
                func.coalesce(ViajesRepository._clean_numeric(ViajesModel.bol_ruta), 0)
            ).label("boletos_oficina"),
            func.sum(ViajesRepository._clean_numeric(ViajesModel.bol_ruta)).label("boletos_ruta"),
            func.count(ViajesModel.n_bus).label("cantidad_viajes")
        ).group_by(trayecto_label)
        
        query = ViajesRepository._apply_filters(query, db, **f)
        return query.all()

    @staticmethod
    def get_sales_distribution(db: Session, **f):
        v_total = ViajesRepository._clean_numeric(ViajesModel.venta)
        v_ruta = ViajesRepository._clean_numeric(ViajesModel.ven_ruta)
        
        # Agrupamos directamente por la misma lógica híbrida que prioriza origen - destino
        trayecto_label = func.upper(
            case(
                (
                    and_(
                        ViajesModel.origen.isnot(None),
                        ViajesModel.origen != '',
                        ViajesModel.destino.isnot(None),
                        ViajesModel.destino != ''
                    ),
                    func.concat(ViajesModel.origen, ' - ', ViajesModel.destino)
                ),
                else_=func.coalesce(
                    ViajesModel.trayecto,
                    ViajesModel.nombre,
                    cast("RUTA DESCONOCIDA", String)
                )
            )
        )

        query = db.query(
            trayecto_label.label("trayecto"),
            func.sum(v_total - v_ruta).label("venta_boleteria"),
            func.sum(v_ruta).label("venta_ruta"),
            func.sum(
                func.coalesce(ViajesRepository._clean_numeric(ViajesModel.boletos), 0) - 
                func.coalesce(ViajesRepository._clean_numeric(ViajesModel.bol_ruta), 0)
            ).label("boletos_boleteria"),
            func.sum(ViajesRepository._clean_numeric(ViajesModel.bol_ruta)).label("boletos_ruta")
        ).filter(trayecto_label != None, trayecto_label != '-').group_by(trayecto_label)
        
        query = ViajesRepository._apply_filters(query, db, **f)
        return query.all()

    @staticmethod
    def get_classification_performance(db: Session, **f):
        v_total = ViajesRepository._clean_numeric(ViajesModel.venta)
        v_ruta = ViajesRepository._clean_numeric(ViajesModel.ven_ruta)
        dyn_clasif = ViajesRepository._get_dynamic_clasificacion()

        query = db.query(
            dyn_clasif.label("clasificacion"),
            func.sum(v_total - v_ruta).label("venta_boleteria"),
            func.sum(v_ruta).label("venta_ruta"),
            func.sum(ViajesRepository._passengers_expr()).label("boletos_totales"),
            func.sum(ViajesRepository._clean_numeric(ViajesModel.cant_asientos)).label("asientos_totales"),
            func.count(ViajesModel.n_bus).label("cantidad_viajes")
        ).group_by(dyn_clasif)
        
        query = ViajesRepository._apply_filters(query, db, **f)
        return query.all()

    @staticmethod
    def get_daily_performance(db: Session, **f):
        v_total = ViajesRepository._clean_numeric(ViajesModel.venta)
        v_ruta = ViajesRepository._clean_numeric(ViajesModel.ven_ruta)

        query = db.query(
            ViajesModel.dia_semana,
            func.avg(v_total - v_ruta).label("venta_boleteria_avg"),
            func.avg(v_ruta).label("venta_ruta_avg"),
            func.sum(ViajesRepository._passengers_expr()).label("suma_boletos"),
            func.sum(ViajesRepository._clean_numeric(ViajesModel.cant_asientos)).label("suma_asientos"),
            func.count(ViajesModel.n_bus).label("cantidad_viajes")
        ).group_by(ViajesModel.dia_semana)

        query = ViajesRepository._apply_filters(query, db, **f)
        results = query.all()
        return sorted(results, key=lambda x: ViajesRepository._get_day_order(x.dia_semana))

    @staticmethod
    def get_low_occupancy(db: Session, threshold: float, **f):
        # Criterio operativo: pasajeros totales / asientos.
        pax = ViajesRepository._passengers_expr()
        seats = ViajesRepository._clean_numeric(ViajesModel.cant_asientos)
        
        # Evitar división por cero en el query
        safe_seats = func.nullif(seats, 0)
        occ_calc = pax / safe_seats

        query = db.query(ViajesModel).filter(occ_calc < (threshold / 100))
        query = ViajesRepository._apply_filters(query, db, **f)
        
        results = query.order_by(occ_calc.asc()).all()
        
        # Formatear resultados para consistencia
        for row in results:
            ViajesRepository._apply_occupancy(row)
        
        return results

    @staticmethod
    def get_dynamic_catalogs(db: Session, **f):
        from app.modules.common.repository.common_repository import CommonRepository
        
        # Helper to create filtered queries excluding specific self-filtering parameter
        def get_filtered_query(exclude_key=None):
            q = db.query(ViajesModel)
            params = {k: v for k, v in f.items() if k != exclude_key}
            return ViajesRepository._apply_filters(q, db, **params)

        # Base filter using all active parameters (useful for dias, clasificaciones, fechas)
        base_query = get_filtered_query()

        dias_raw = [r[0] for r in base_query.with_entities(ViajesModel.dia_semana).distinct().all() if r[0]]
        dyn_clasif = ViajesRepository._get_dynamic_clasificacion()
        clasifics = [r[0] for r in base_query.with_entities(dyn_clasif).distinct().all() if r[0]]
        fechas_raw = [r[0] for r in base_query.with_entities(ViajesModel.fecha_salida).distinct().all() if r[0]]

        # Exclude 'ruta' (displayed as Trayecto) from its own catalog
        rutas_query = get_filtered_query('ruta')
        rutas_raw = sorted(list(set([r[0] for r in rutas_query.with_entities(ViajesModel.nombre).distinct().all() if r[0]])))

        # Exclude 'n_bus' (displayed as Bus) from its own catalog
        buses_query = get_filtered_query('n_bus')
        buses = sorted(list(set([r[0] for r in buses_query.with_entities(ViajesModel.n_bus).distinct().all() if r[0]])))

        # Exclude 'hora_salida' (displayed as Hora) from its own catalog
        horas_query = get_filtered_query('hora_salida')
        horas = [
            r[0].strftime("%H:%M") if hasattr(r[0], 'strftime') else str(r[0])
            for r in horas_query.with_entities(ViajesModel.hora_salida).distinct().all() if r[0]
        ]
        
        # Exclude 'conductor' from its own catalog
        f_no_cond = {k: v for k, v in f.items() if k != "conductor"}
        cond_query = db.query(
            func.concat(ConductoresModel.nombre, ' ', ConductoresModel.apellido).distinct()
        ).select_from(ViajesModel).outerjoin(BusesModel, func.trim(BusesModel.n_bus) == func.trim(ViajesModel.n_bus)
        ).outerjoin(ViajeMaestroModel, and_(
            ViajeMaestroModel.id_bus == BusesModel.id,
            ViajeMaestroModel.fecha_salida == ViajesModel.fecha_salida,
            func.substr(cast(ViajeMaestroModel.hora_salida, String), 1, 5) == func.substr(cast(ViajesModel.hora_salida, String), 1, 5)
        )).outerjoin(ConductoresModel, ConductoresModel.id == ViajeMaestroModel.id_conductor1)
        
        cond_query = ViajesRepository._apply_filters(cond_query, db, **f_no_cond)
        conductores = [r[0] for r in cond_query.all() if r[0]]

        # Exclude 'trayecto' (displayed as Ruta) from its own catalog
        trayectos_query = get_filtered_query('trayecto')
        trayectos_list = [
            f"{r[0]} - {r[1]}".upper()
            for r in trayectos_query.with_entities(ViajesModel.origen, ViajesModel.destino).distinct().all()
            if r[0] and r[1]
        ]
        trayectos_list = sorted(list(set(trayectos_list)))

        return {
            "dias_semana": sorted(dias_raw, key=lambda x: ViajesRepository._get_day_order(x)),
            "clasificaciones": sorted(clasifics),
            "trayectos": trayectos_list,
            "rutas": rutas_raw,
            "buses": buses,
            "fechas": sorted([f.strftime("%Y-%m-%d") for f in fechas_raw]),
            "horas_salida": sorted(horas),
            "conductores": sorted(list(set(conductores)))
        }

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
        fechas: Optional[List[date]] = None,
        count_only: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Retorna pasajes reales de raw.pasajes asociados a los filtros del dashboard.
        Las fechas son opcionales; si no vienen, retorna todos los datos disponibles.
        """
        def get_columns(table_name: str) -> set:
            rows = db.execute(
                text("""
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'raw'
                      AND table_name = :table_name
                """),
                {"table_name": table_name}
            ).fetchall()
            return {row.column_name for row in rows}

        def first_existing(columns: set, candidates: List[str]) -> Optional[str]:
            return next((column for column in candidates if column in columns), None)

        pasajes_columns = get_columns("pasajes")
        servicios_columns = get_columns("servicios")

        p_id = first_existing(pasajes_columns, ["id_pasaje", "idpasaje"])
        p_servicio = first_existing(pasajes_columns, ["id_servicio", "idservicio"])
        p_fecha_salida = first_existing(pasajes_columns, ["fecha_hora_salida", "fechahorasalida", "fecha_salida", "fecha_salida_pasaje"])
        p_ruta = first_existing(pasajes_columns, ["ruta"])
        p_origen = first_existing(pasajes_columns, ["origen"])
        p_destino = first_existing(pasajes_columns, ["destino"])
        p_asiento = first_existing(pasajes_columns, ["asiento"])
        p_nombre = first_existing(pasajes_columns, ["nombre"])
        p_apellido = first_existing(pasajes_columns, ["apellido"])

        s_id = first_existing(servicios_columns, ["servicio", "servicio_id"])
        s_fecha_salida = first_existing(servicios_columns, ["fecha_salida", "fechasalida"])
        s_hora_salida = first_existing(servicios_columns, ["hora_salida", "horasalida"])
        s_ruta = first_existing(servicios_columns, ["ruta"])
        s_origen = first_existing(servicios_columns, ["origen"])
        s_destino = first_existing(servicios_columns, ["destino"])
        s_bus = first_existing(servicios_columns, ["nbus", "n_bus", "bus"])

        numero_boleto_expr = f"p.{p_id}::text" if p_id else "''"
        id_servicio_expr = f"p.{p_servicio}::text" if p_servicio else "''"
        asiento_expr = f"p.{p_asiento}::text" if p_asiento else "NULL::text"
        nombre_expr = f"NULLIF(TRIM(p.{p_nombre}), '')" if p_nombre else "NULL"
        apellido_expr = f"NULLIF(TRIM(p.{p_apellido}), '')" if p_apellido else "NULL"
        nombre_pasajero_expr = f"CONCAT_WS(' ', {nombre_expr}, {apellido_expr})"

        fecha_candidates = []
        if p_fecha_salida:
            fecha_candidates.append(f"CAST(p.{p_fecha_salida} AS date)")
        if s_fecha_salida:
            fecha_candidates.append(f"CAST(s.{s_fecha_salida} AS date)")
        fecha_salida_expr = f"COALESCE({', '.join(fecha_candidates)})" if fecha_candidates else "NULL::date"

        ruta_candidates = [expr for expr in [
            f"s.{s_ruta}" if s_ruta else None,
            f"p.{p_ruta}" if p_ruta else None
        ] if expr]
        origen_candidates = [expr for expr in [
            f"s.{s_origen}" if s_origen else None,
            f"p.{p_origen}" if p_origen else None
        ] if expr]
        destino_candidates = [expr for expr in [
            f"s.{s_destino}" if s_destino else None,
            f"p.{p_destino}" if p_destino else None
        ] if expr]

        ruta_expr = f"COALESCE({', '.join(ruta_candidates)})" if ruta_candidates else "NULL::text"
        origen_expr = f"COALESCE({', '.join(origen_candidates)})" if origen_candidates else "NULL::text"
        destino_expr = f"COALESCE({', '.join(destino_candidates)})" if destino_candidates else "NULL::text"
        hora_candidates = []
        if s_hora_salida:
            hora_candidates.append(f"s.{s_hora_salida}::text")
        if p_fecha_salida:
            hora_candidates.append(f"CAST(p.{p_fecha_salida} AS time)::text")
        hora_salida_expr = f"COALESCE({', '.join(hora_candidates)})" if hora_candidates else "NULL::text"

        join_sql = ""
        if p_servicio and s_id:
            join_sql = f"LEFT JOIN raw.servicios s ON TRIM(p.{p_servicio}::text) = TRIM(s.{s_id}::text)"
        else:
            join_sql = "LEFT JOIN raw.servicios s ON false"

        view_join_conditions = [f"v.fecha_salida = {fecha_salida_expr}"]
        view_join_conditions.append(f"SUBSTR(v.hora_salida::text, 1, 5) = SUBSTR({hora_salida_expr}, 1, 5)")
        if s_bus:
            view_join_conditions.append(f"(s.{s_bus} IS NULL OR TRIM(v.n_bus::text) = TRIM(s.{s_bus}::text))")
        view_join_sql = f"""
            LEFT JOIN public.vw_ocupacion_viajes v
              ON {' AND '.join(view_join_conditions)}
        """
        v_venta_text = "CAST(v.venta AS text)"
        def clean_numeric_sql(value_sql: str) -> str:
            return f"""
            CASE
                WHEN {value_sql} LIKE '%,%' AND {value_sql} LIKE '%.%'
                    THEN regexp_replace(replace(replace({value_sql}, '.', ''), ',', '.'), '[^0-9.]', '', 'g')
                WHEN {value_sql} LIKE '%,%'
                    THEN regexp_replace(replace({value_sql}, ',', '.'), '[^0-9.]', '', 'g')
                ELSE regexp_replace({value_sql}, '[^0-9.]', '', 'g')
            END
        """
        v_venta_clean_sql = clean_numeric_sql(v_venta_text)
        v_boletos_clean_sql = clean_numeric_sql("CAST(v.boletos AS text)")
        v_asientos_clean_sql = clean_numeric_sql("CAST(v.cant_asientos AS text)")

        params: Dict[str, Any] = {}
        filters = [
            f"""
              AND v.fecha_salida IS NOT NULL
              AND (
                  v.clasificacion IS NULL
                  OR v.clasificacion NOT ILIKE '%ESPECIAL%'
              )
              AND (
                  v.nombre IS NULL
                  OR v.nombre NOT ILIKE '%VIAJE ESPECIAL%'
              )
              AND CAST(NULLIF({v_venta_clean_sql}, '') AS double precision) > 0
              AND CAST(NULLIF({v_boletos_clean_sql}, '') AS double precision) > 0
              AND CAST(NULLIF({v_asientos_clean_sql}, '') AS double precision) > 0
            """
        ]

        if fecha_inicio:
            params["fecha_inicio"] = fecha_inicio
            params["fecha_fin"] = fecha_fin or fecha_inicio
            filters.append("AND v.fecha_salida BETWEEN :fecha_inicio AND :fecha_fin")

        view_filters = []

        if dia_semana:
            params["dia_semana"] = dia_semana
            view_filters.append("v.dia_semana = :dia_semana")

        if clasificacion:
            params["clasificacion"] = clasificacion
            dyn_clasif_sql = """
                CASE
                    WHEN (v.clasificacion IS NULL OR v.clasificacion = '')
                         AND (
                             UPPER(v.nombre) LIKE '%STGO%'
                             OR UPPER(v.nombre) LIKE '%SANTIAGO%'
                             OR UPPER(v.nombre) LIKE '%MELI%'
                             OR UPPER(v.nombre) LIKE '%MELIPEUCO%'
                         )
                    THEN 'SANTIAGO'
                    WHEN (v.clasificacion IS NULL OR v.clasificacion = '')
                         AND (
                             UPPER(v.nombre) LIKE '%CAÃ‘ETE%'
                             OR UPPER(v.nombre) LIKE '%RURAL%'
                         )
                    THEN 'RURAL'
                    ELSE v.clasificacion
                END
            """
            if clasificacion == "RURAL":
                view_filters.append(f"""
                    (
                        {dyn_clasif_sql} = :clasificacion
                        OR v.nombre IN (
                            SELECT nombre
                            FROM rutas
                            WHERE clasificacion = 'RURAL' OR tipo_ruta = 'RURAL'
                        )
                    )
                """)
            else:
                view_filters.append(f"{dyn_clasif_sql} = :clasificacion")

        if fechas:
            fechas_list = fechas if isinstance(fechas, list) else [fechas]
            placeholders = []
            for idx, value in enumerate(fechas_list):
                key = f"fecha_{idx}"
                params[key] = value
                placeholders.append(f":{key}")
            view_filters.append(f"v.fecha_salida IN ({', '.join(placeholders)})")

        if view_filters:
            filters.append(f"AND {' AND '.join(view_filters)}")

        def add_in_filter(values, column_sql: str, prefix: str):
            if not values:
                return
            normalized = values if isinstance(values, list) else [values]
            placeholders = []
            for idx, value in enumerate(normalized):
                key = f"{prefix}_{idx}"
                params[key] = value
                placeholders.append(f":{key}")
            filters.append(f"AND {column_sql} IN ({', '.join(placeholders)})")

        add_in_filter(ruta, "v.nombre", "ruta")
        add_in_filter(n_bus, "v.n_bus", "n_bus")
        add_in_filter(hora_salida, "v.hora_salida", "hora_salida")

        if trayecto:
            trayectos = trayecto if isinstance(trayecto, list) else [trayecto]
            trayecto_filters = []
            for idx, value in enumerate(trayectos):
                t_clean = str(value).upper().strip()
                parts = [p.strip() for p in t_clean.split("-") if p.strip()]
                
                if len(parts) == 2:
                    p1_key = f"t_p1_{idx}"
                    p2_key = f"t_p2_{idx}"
                    params[p1_key] = f"%{parts[0]}%"
                    params[p2_key] = f"%{parts[1]}%"
                    
                    key = f"trayecto_{idx}"
                    compact_key = f"trayecto_compact_{idx}"
                    params[key] = f"%{t_clean}%"
                    params[compact_key] = f"%{t_clean.replace(' - ', '-').replace(' -', '-').replace('- ', '-')}%"
                    
                    trayecto_filters.append(f"""
                        (
                            (v.origen ILIKE :{p1_key} AND v.destino ILIKE :{p2_key})
                            OR UPPER(COALESCE(v.trayecto, CONCAT(COALESCE(v.origen, ''), '-', COALESCE(v.destino, '')), v.nombre)) ILIKE :{key}
                            OR UPPER(COALESCE(v.trayecto, CONCAT(COALESCE(v.origen, ''), '-', COALESCE(v.destino, '')), v.nombre)) ILIKE :{compact_key}
                        )
                    """)
                else:
                    key = f"trayecto_{idx}"
                    compact_key = f"trayecto_compact_{idx}"
                    params[key] = f"%{t_clean}%"
                    params[compact_key] = f"%{t_clean.replace(' - ', '-').replace(' -', '-').replace('- ', '-')}%"
                    
                    trayecto_filters.append(f"""
                        (
                            UPPER(COALESCE(v.trayecto, CONCAT(COALESCE(v.origen, ''), '-', COALESCE(v.destino, '')), v.nombre)) ILIKE :{key}
                            OR UPPER(COALESCE(v.trayecto, CONCAT(COALESCE(v.origen, ''), '-', COALESCE(v.destino, '')), v.nombre)) ILIKE :{compact_key}
                            OR v.origen ILIKE :{key}
                            OR v.destino ILIKE :{key}
                        )
                    """)
            filters.append(f"AND ({' OR '.join(trayecto_filters)})")

        if conductor:
            conductores = conductor if isinstance(conductor, list) else [conductor]
            conductor_filters = []
            for idx, value in enumerate(conductores):
                key = f"conductor_{idx}"
                params[key] = f"%{str(value).strip()}%"
                conductor_columns = [
                    col for col in ["conductor1", "conductor2", "auxiliar"]
                    if col in servicios_columns
                ]
                if conductor_columns:
                    conductor_filters.append(
                        "(" + " OR ".join([f"s.{col} ILIKE :{key}" for col in conductor_columns]) + ")"
                    )
            if conductor_filters:
                filters.append(f"AND ({' OR '.join(conductor_filters)})")

        base_sql = f"""
            SELECT
                {numero_boleto_expr} AS numero_boleto,
                {nombre_pasajero_expr} AS nombre_pasajero,
                NULLIF(LOWER(TRIM(p.email)), '') AS email,
                NULLIF(TRIM(p.telefono), '') AS telefono,
                {asiento_expr} AS asiento,
                COALESCE({id_servicio_expr}, '') AS id_servicio,
                {ruta_expr} AS ruta,
                {origen_expr} AS origen,
                {destino_expr} AS destino,
                {fecha_salida_expr} AS fecha_salida,
                {hora_salida_expr} AS hora_salida
            FROM raw.pasajes p
            {join_sql}
            {view_join_sql}
            WHERE 1 = 1
              {' '.join(filters)}
        """

        if count_only:
            sql = text(f"SELECT COUNT(*) AS total FROM ({base_sql}) pasajes_filtrados")
            row = db.execute(sql, params).first()
            return int(row.total or 0) if row else 0

        sql = text(f"{base_sql} ORDER BY fecha_salida DESC NULLS LAST, numero_boleto")
        rows = db.execute(sql, params).fetchall()
        return [dict(row._mapping) for row in rows]

    @staticmethod
    def get_pasajes_contactos_count(db: Session, **f) -> int:
        return ViajesRepository.get_pasajes_contactos(db, count_only=True, **f)

    @staticmethod
    def get_stats_especiales_blanco(db: Session, fecha_inicio: Optional[date] = None, fecha_fin: Optional[date] = None):
        """
        Retorna totales agregados para viajes Especiales y En Blanco (clasificación None/vacía).
        """
        v_total = ViajesRepository._clean_numeric(ViajesModel.venta)
        v_ruta = ViajesRepository._clean_numeric(ViajesModel.ven_ruta)
        
        query = db.query(
            func.sum(ViajesRepository._passengers_expr()).label("total_boletos"),
            func.sum(v_total - v_ruta).label("total_venta_boleteria"),
            func.sum(v_ruta).label("total_venta_ruta"),
            func.count(ViajesModel.n_bus).label("total_vjs")
        )
        
        if fecha_inicio:
            query = query.filter(cast(ViajesModel.fecha_salida, Date) >= fecha_inicio)
        if fecha_fin:
            query = query.filter(cast(ViajesModel.fecha_salida, Date) <= fecha_fin)
            
        # Filtro exclusivo para viajes ESPECIALES o EN BLANCO (clasificación None o vacía)
        query = query.filter(
            or_(
                ViajesModel.clasificacion.is_(None),
                ViajesModel.clasificacion == "",
                ViajesModel.clasificacion.ilike("%ESPECIAL%"),
                ViajesModel.nombre.ilike("%VIAJE ESPECIAL%")
            )
        )
        
        # Filtro de negocio: solo viajes con venta real
        query = query.filter(v_total > 0)
        
        return query.first()

    @staticmethod
    def get_viajes_especiales_blanco(db: Session, fecha_inicio: Optional[date] = None, fecha_fin: Optional[date] = None):
        """
        Retorna el listado de viajes Especiales y En Blanco (clasificación None/vacía) con ventas mayores a 0.
        """
        query = db.query(ViajesModel)
        
        if fecha_inicio:
            query = query.filter(cast(ViajesModel.fecha_salida, Date) >= fecha_inicio)
        if fecha_fin:
            query = query.filter(cast(ViajesModel.fecha_salida, Date) <= fecha_fin)
            
        # Filtro exclusivo para viajes ESPECIALES o EN BLANCO (clasificación None o vacía)
        query = query.filter(
            or_(
                ViajesModel.clasificacion.is_(None),
                ViajesModel.clasificacion == "",
                ViajesModel.clasificacion.ilike("%ESPECIAL%"),
                ViajesModel.nombre.ilike("%VIAJE ESPECIAL%")
            )
        )
        
        # Filtro de negocio: solo viajes con venta real
        v_total = ViajesRepository._clean_numeric(ViajesModel.venta)
        query = query.filter(v_total > 0)
        
        results = query.order_by(ViajesModel.fecha_salida.desc()).all()
        
        # Formatear el trayecto y la ocupación para consistencia
        for row in results:
            ViajesRepository._apply_occupancy(row)
                
        return results
