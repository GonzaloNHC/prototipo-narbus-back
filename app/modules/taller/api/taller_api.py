from datetime import date
from typing import Optional, List

from fastapi import APIRouter, Depends, Query, File, UploadFile, HTTPException
import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.deps import check_role, get_db
from app.modules.gestion_usuario.models.rol import Role
from app.modules.taller.models.taller_models import ObjetoModel, ConsumoModel

router = APIRouter(
    prefix="/taller",
    tags=["Taller"],
    dependencies=[Depends(check_role([Role.ADMIN, Role.ANALISTA_FLOTA]))],
)


def _rows(result):
    return [dict(row._mapping) for row in result]


def _table_exists(db: Session, table_name: str, schema: str = "public") -> bool:
    return bool(db.execute(text("""
        SELECT 1
        FROM information_schema.tables
        WHERE table_schema = :schema AND table_name = :table
        LIMIT 1
    """), {"schema": schema, "table": table_name}).first())


def _columns(db: Session, table_name: str, schema: str = "public") -> set[str]:
    rows = db.execute(text("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = :schema AND table_name = :table
    """), {"schema": schema, "table": table_name}).fetchall()
    return {row[0] for row in rows}


def _pick(cols: set[str], *names: str) -> Optional[str]:
    for name in names:
        if name in cols:
            return name
    return None


def _identifier(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def _resolve_schema(db: Session):
    compras_table = "consumos" if _table_exists(db, "consumos") else "compras"
    objetos_table = "objetos"
    buses_table = "buses"

    compras_cols = _columns(db, compras_table)
    objetos_cols = _columns(db, objetos_table) if _table_exists(db, objetos_table) else set()
    buses_cols = _columns(db, buses_table) if _table_exists(db, buses_table) else set()

    return {
        "compras_table": compras_table,
        "objetos_table": objetos_table,
        "buses_table": buses_table,
        "compras_cols": compras_cols,
        "objetos_cols": objetos_cols,
        "buses_cols": buses_cols,
        "fecha": _pick(compras_cols, "fecha_compra", "fecha_consumo", "fecha"),
        "fecha_consumo": _pick(compras_cols, "fecha_consumo", "fecha_compra", "fecha"),
        "ciudad": _pick(compras_cols, "ciudad_consumo", "ciudad_compra", "ciudad"),
        "total": _pick(compras_cols, "total_c_i", "total_C_I", "total", "costo_total", "c_iva"),
        "cantidad": _pick(compras_cols, "cantidad"),
        "proveedor": _pick(compras_cols, "proveedor"),
        "destino": _pick(compras_cols, "destino"),
        "bus": _pick(compras_cols, "n_bus1", "n_bus", "bus", "id_bus1"),
        "bus_alt": _pick(compras_cols, "n_bus2"),
        "id_objeto": _pick(compras_cols, "id_objeto", "objeto_id"),
        "descripcion": _pick(objetos_cols, "descripcion", "descripción", "nombre"),
        "clasificacion1": _pick(objetos_cols, "clasificacion1", "clasificación1", "clasidicacion"),
        "clasificacion2": _pick(objetos_cols, "clasificacion2", "clasificación2", "clasificacion"),
        "modelo_bus": _pick(buses_cols, "modelo", "Modelo_Bus"),
        "tipo_bus": _pick(buses_cols, "tipo_bus", "tipo"),
        "bus_clasificacion": _pick(buses_cols, "clasificacion"),
        "bus_id": _pick(buses_cols, "id"),
        "bus_n": _pick(buses_cols, "n_bus"),
    }


def _base_from(schema):
    c = "c"
    o = "o"
    b = "b"
    compras = f"public.{_identifier(schema['compras_table'])} {c}"
    joins = []

    if schema["id_objeto"] and schema["descripcion"]:
        joins.append(
            f"LEFT JOIN public.{_identifier(schema['objetos_table'])} {o} "
            f"ON {o}.{_identifier('id_objeto')} = {c}.{_identifier(schema['id_objeto'])}"
        )

    if schema["bus"] and schema["bus_n"] and schema["bus_id"]:
        bus_col = schema["bus"]
        if bus_col.startswith("id_"):
            joins.append(
                f"LEFT JOIN public.{_identifier(schema['buses_table'])} {b} "
                f"ON {b}.{_identifier(schema['bus_id'])} = {c}.{_identifier(bus_col)}"
            )
        else:
            joins.append(
                f"LEFT JOIN public.{_identifier(schema['buses_table'])} {b} "
                f"ON CAST({b}.{_identifier(schema['bus_n'])} AS TEXT) = CAST({c}.{_identifier(bus_col)} AS TEXT)"
            )

    return compras + "\n" + "\n".join(joins)


def _where(schema, fecha_inicio: Optional[date], fecha_fin: Optional[date], n_bus: Optional[str], clasificacion: Optional[str], ciudad: Optional[str], proveedor: Optional[str], tipo_bus: Optional[str], sin_mantencion: bool = False):
    clauses = []
    params = {}

    if schema["fecha"]:
        if fecha_inicio:
            clauses.append(f"CAST(c.{_identifier(schema['fecha'])} AS DATE) >= :fecha_inicio")
            params["fecha_inicio"] = fecha_inicio
        if fecha_fin:
            clauses.append(f"CAST(c.{_identifier(schema['fecha'])} AS DATE) <= :fecha_fin")
            params["fecha_fin"] = fecha_fin
    if n_bus and schema["bus"]:
        clauses.append(f"CAST(c.{_identifier(schema['bus'])} AS TEXT) = :n_bus")
        params["n_bus"] = str(n_bus)
    if clasificacion and schema["clasificacion1"]:
        clauses.append(f"COALESCE(o.{_identifier(schema['clasificacion1'])}, 'Sin clasificacion') = :clasificacion")
        params["clasificacion"] = clasificacion
    if ciudad and schema["ciudad"]:
        clauses.append(f"COALESCE(c.{_identifier(schema['ciudad'])}, 'Sin ciudad') = :ciudad")
        params["ciudad"] = ciudad
    if proveedor and schema["proveedor"]:
        clauses.append(f"COALESCE(c.{_identifier(schema['proveedor'])}, 'Sin proveedor') = :proveedor")
        params["proveedor"] = proveedor
    if tipo_bus and schema["tipo_bus"]:
        clauses.append(f"COALESCE(b.{_identifier(schema['tipo_bus'])}, 'Sin tipo') = :tipo_bus")
        params["tipo_bus"] = tipo_bus
    if sin_mantencion and schema["id_objeto"]:
        clauses.append(f"c.{_identifier(schema['id_objeto'])} != 1533")

    return ("WHERE " + " AND ".join(clauses)) if clauses else "", params


def _sum_total(schema) -> str:
    return f"COALESCE(SUM(c.{_identifier(schema['total'])}), 0)::float" if schema["total"] else "0::float"


def _month_expr(schema) -> str:
    return f"TO_CHAR(DATE_TRUNC('month', c.{_identifier(schema['fecha'])}), 'YYYY-MM')" if schema["fecha"] else "'Sin fecha'"


def _group_expr(col_ref: str, fallback: str) -> str:
    return f"COALESCE(NULLIF(CAST({col_ref} AS TEXT), ''), '{fallback}')"


@router.get("/dashboard")
def get_taller_dashboard(
    fecha_inicio: Optional[date] = Query(None),
    fecha_fin: Optional[date] = Query(None),
    n_bus: Optional[str] = Query(None),
    clasificacion: Optional[str] = Query(None),
    ciudad: Optional[str] = Query(None),
    proveedor: Optional[str] = Query(None),
    tipo_bus: Optional[str] = Query(None),
    sin_mantencion: bool = Query(False),
    limit: int = Query(200, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    schema = _resolve_schema(db)
    base_from = _base_from(schema)
    where_sql, params = _where(schema, fecha_inicio, fecha_fin, n_bus, clasificacion, ciudad, proveedor, tipo_bus, sin_mantencion)
    total_expr = _sum_total(schema)
    month_expr = _month_expr(schema)

    if not schema["total"]:
        return {"error": "No se encontro columna total_c_i/total en la tabla de consumos/compras"}

    kpis = db.execute(text(f"""
        SELECT
            COUNT(*)::int AS registros,
            COUNT(DISTINCT {f"c.{_identifier(schema['bus'])}" if schema['bus'] else "NULL"})::int AS buses,
            COUNT(DISTINCT {f"c.{_identifier(schema['id_objeto'])}" if schema['id_objeto'] else "NULL"})::int AS objetos,
            {total_expr} AS gasto,
            COALESCE(SUM({f"c.{_identifier(schema['cantidad'])}" if schema['cantidad'] else "0"}), 0)::float AS cantidad
        FROM {base_from}
        {where_sql}
    """), params).mappings().first() or {}

    by_month = _rows(db.execute(text(f"""
        SELECT {month_expr} AS periodo, {total_expr} AS gasto
        FROM {base_from}
        {where_sql}
        GROUP BY DATE_TRUNC('month', c.{_identifier(schema['fecha'])})
        ORDER BY DATE_TRUNC('month', c.{_identifier(schema['fecha'])})
    """), params)) if schema["fecha"] else []

    city_ref = f"c.{_identifier(schema['ciudad'])}" if schema["ciudad"] else "'Sin ciudad'"
    by_month_city = _rows(db.execute(text(f"""
        SELECT {month_expr} AS periodo, {_group_expr(city_ref, 'Sin ciudad')} AS ciudad, {total_expr} AS gasto
        FROM {base_from}
        {where_sql}
        GROUP BY DATE_TRUNC('month', c.{_identifier(schema['fecha'])}), {_group_expr(city_ref, 'Sin ciudad')}
        ORDER BY DATE_TRUNC('month', c.{_identifier(schema['fecha'])})
    """), params)) if schema["fecha"] else []

    provider_ref = f"c.{_identifier(schema['proveedor'])}" if schema["proveedor"] else "'Sin proveedor'"
    by_provider = _rows(db.execute(text(f"""
        SELECT {_group_expr(provider_ref, 'Sin proveedor')} AS proveedor, {total_expr} AS gasto
        FROM {base_from}
        {where_sql}
        GROUP BY {_group_expr(provider_ref, 'Sin proveedor')}
        ORDER BY gasto DESC
        LIMIT 15
    """), params))

    bus_ref = f"c.{_identifier(schema['bus'])}" if schema["bus"] else "'Sin bus'"
    by_bus = _rows(db.execute(text(f"""
        SELECT {_group_expr(bus_ref, 'Sin bus')} AS n_bus, {total_expr} AS gasto
        FROM {base_from}
        {where_sql}
        GROUP BY {_group_expr(bus_ref, 'Sin bus')}
        ORDER BY gasto DESC
        LIMIT 20
    """), params))

    class1_ref = f"o.{_identifier(schema['clasificacion1'])}" if schema["clasificacion1"] else "'Sin clasificacion'"
    class2_ref = f"o.{_identifier(schema['clasificacion2'])}" if schema["clasificacion2"] else class1_ref
    desc_ref = f"o.{_identifier(schema['descripcion'])}" if schema["descripcion"] else "'Sin descripcion'"

    by_classification = _rows(db.execute(text(f"""
        SELECT {_group_expr(class1_ref, 'Sin clasificacion')} AS clasificacion, {total_expr} AS gasto
        FROM {base_from}
        {where_sql}
        GROUP BY {_group_expr(class1_ref, 'Sin clasificacion')}
        ORDER BY gasto DESC
        LIMIT 20
    """), params))

    ranking = _rows(db.execute(text(f"""
        SELECT {_group_expr(class2_ref, 'Sin clasificacion')} AS clasificacion, {total_expr} AS gasto
        FROM {base_from}
        {where_sql}
        GROUP BY {_group_expr(class2_ref, 'Sin clasificacion')}
        ORDER BY gasto DESC
        LIMIT 20
    """), params))

    by_description = _rows(db.execute(text(f"""
        SELECT {_group_expr(desc_ref, 'Sin descripcion')} AS descripcion, {total_expr} AS gasto
        FROM {base_from}
        {where_sql}
        GROUP BY {_group_expr(desc_ref, 'Sin descripcion')}
        ORDER BY gasto DESC
        LIMIT 20
    """), params))

    category_names = ["Servicios", "Repuestos", "Neumáticos", "Parabrisas Y Vidrios", "Eléctrico", "Lubricante", "Carrocería", "Insumos"]
    category_monthly = {}
    category_breakdown = {}

    category_filters = {
        "Servicios": "UPPER(o.{col}) LIKE '%SERVICIO%' OR UPPER(o.{col}) = 'MANTENCION' OR UPPER(o.{col}) = 'CAMILO'",
        "Repuestos": "UPPER(o.{col}) LIKE '%MOTOR%' OR UPPER(o.{col}) LIKE '%FRENO%' OR UPPER(o.{col}) LIKE '%TRANSMISION%' OR UPPER(o.{col}) LIKE '%CORREA%' OR UPPER(o.{col}) LIKE '%SUSPENSION%' OR UPPER(o.{col}) LIKE '%RODAMIENTO%' OR UPPER(o.{col}) LIKE '%RETEN%' OR UPPER(o.{col}) LIKE '%CAJA%' OR UPPER(o.{col}) LIKE '%EJE%' OR UPPER(o.{col}) LIKE '%PUENTE%' OR UPPER(o.{col}) LIKE '%DIRECCION%' OR UPPER(o.{col}) LIKE '%FLEXIBLE%' OR UPPER(o.{col}) LIKE '%REPUESTO%'",
        "Neumáticos": "UPPER(o.{col}) LIKE '%NEUMAT%'",
        "Parabrisas Y Vidrios": "UPPER(o.{col}) LIKE '%PARABRISA%' OR UPPER(o.{col}) LIKE '%VIDRIO%' OR UPPER(o.{col}) LIKE '%LUNETA%'",
        "Eléctrico": "UPPER(o.{col}) LIKE '%ELECTR%' OR UPPER(o.{col}) LIKE '%FAROL%' OR UPPER(o.{col}) LIKE '%SENSOR%' OR UPPER(o.{col}) LIKE '%FUSIBLE%' OR UPPER(o.{col}) LIKE '%AMPOLLETA%' OR UPPER(o.{col}) LIKE '%AUDIO%' OR UPPER(o.{col}) LIKE '%COMPUTACION%' OR UPPER(o.{col}) LIKE '%VELOCIDAD%'",
        "Lubricante": "UPPER(o.{col}) LIKE '%ACEITE%' OR UPPER(o.{col}) = 'GRASA' OR UPPER(o.{col}) LIKE '%LUBRICANT%' OR UPPER(o.{col}) LIKE '%ADITIVO%' OR UPPER(o.{col}) LIKE '%FILTRO%' OR UPPER(o.{col}) LIKE '%CAÑERIA%' OR UPPER(o.{col}) LIKE '%LIQUIDO%' OR UPPER(o.{col}) LIKE '%GASES%'",
        "Carrocería": "UPPER(o.{col}) LIKE '%CARROCERIA%'",
        "Insumos": "UPPER(o.{col}) LIKE '%INSUMO%' OR UPPER(o.{col}) LIKE '%FERRETERIA%' OR UPPER(o.{col}) LIKE '%MANGUERA%' OR UPPER(o.{col}) LIKE '%ACOPLE%' OR UPPER(o.{col}) LIKE '%ABRAZADERA%' OR UPPER(o.{col}) LIKE '%HERRAMIENTA%' OR UPPER(o.{col}) LIKE '%SEGURIDAD%' OR UPPER(o.{col}) LIKE '%ASEO%' OR UPPER(o.{col}) LIKE '%ACCESORIO%'",
    }

    for name in category_names:
        col_name = schema['clasificacion1'] if schema['clasificacion1'] else 'clasificacion1'
        filter_expr = category_filters[name].format(col=_identifier(col_name))
        cat_filter = f"{where_sql} {'AND' if where_sql else 'WHERE'} ({filter_expr})"
        category_monthly[name] = _rows(db.execute(text(f"""
            SELECT {month_expr} AS periodo, {total_expr} AS gasto
            FROM {base_from}
            {cat_filter}
            GROUP BY DATE_TRUNC('month', c.{_identifier(schema['fecha'])})
            ORDER BY DATE_TRUNC('month', c.{_identifier(schema['fecha'])})
        """), params)) if schema["fecha"] else []
        category_breakdown[name] = _rows(db.execute(text(f"""
            SELECT {_group_expr(desc_ref, 'Sin descripcion')} AS descripcion, {total_expr} AS gasto
            FROM {base_from}
            {cat_filter}
            GROUP BY {_group_expr(desc_ref, 'Sin descripcion')}
            ORDER BY gasto DESC
            LIMIT 12
        """), params))

    registers = _rows(db.execute(text(f"""
        SELECT
            c.{_identifier(schema['fecha']) if schema['fecha'] else 'ctid'} AS fecha_compra,
            {f"c.{_identifier(schema['fecha_consumo'])}" if schema['fecha_consumo'] else "NULL"} AS fecha_consumo,
            {_group_expr(city_ref, 'Sin ciudad')} AS ciudad,
            {_group_expr(bus_ref, 'Sin bus')} AS n_bus,
            {_group_expr(desc_ref, 'Sin descripcion')} AS descripcion,
            {_group_expr(class1_ref, 'Sin clasificacion')} AS clasificacion1,
            {_group_expr(class2_ref, 'Sin clasificacion')} AS clasificacion2,
            {_group_expr(provider_ref, 'Sin proveedor')} AS proveedor,
            {f"c.{_identifier(schema['destino'])}" if schema['destino'] else "NULL"} AS destino,
            {f"c.{_identifier(schema['cantidad'])}" if schema['cantidad'] else "NULL"} AS cantidad,
            c.{_identifier(schema['total'])}::float AS total_c_i
        FROM {base_from}
        {where_sql}
        ORDER BY {f"c.{_identifier(schema['fecha'])}" if schema['fecha'] else "1"} DESC
        LIMIT :limit
    """), {**params, "limit": limit}))

    catalogs = {
        "buses": _rows(db.execute(text(f"""
            SELECT DISTINCT {_group_expr(bus_ref, 'Sin bus')} AS n_bus
            FROM {base_from}
            WHERE {bus_ref} IS NOT NULL
            ORDER BY n_bus
        """)) if schema["bus"] else []),
        "clasificaciones": _rows(db.execute(text(f"""
            SELECT DISTINCT {_group_expr(class1_ref, 'Sin clasificacion')} AS clasificacion
            FROM {base_from}
            ORDER BY clasificacion
        """))),
        "ciudades": _rows(db.execute(text(f"""
            SELECT DISTINCT {_group_expr(city_ref, 'Sin ciudad')} AS ciudad
            FROM {base_from}
            ORDER BY ciudad
        """))),
        "proveedores": _rows(db.execute(text(f"""
            SELECT DISTINCT {_group_expr(provider_ref, 'Sin proveedor')} AS proveedor
            FROM {base_from}
            ORDER BY proveedor
        """))),
        "tipos_bus": _rows(db.execute(text(f"""
            SELECT DISTINCT {_group_expr(f"b.{_identifier(schema['tipo_bus'])}" if schema['tipo_bus'] else "'Sin tipo'", 'Sin tipo')} AS tipo_bus
            FROM {base_from}
            ORDER BY tipo_bus
        """))) if schema["tipo_bus"] else [],
    }

    return {
        "schema": {
            "compras_table": schema["compras_table"],
            "objetos_table": schema["objetos_table"],
        },
        "kpis": dict(kpis),
        "by_month": by_month,
        "by_month_city": by_month_city,
        "by_provider": by_provider,
        "by_bus": by_bus,
        "by_classification": by_classification,
        "ranking": ranking,
        "by_description": by_description,
        "category_monthly": category_monthly,
        "category_breakdown": category_breakdown,
        "registers": registers,
        "catalogs": catalogs,
    }


@router.get("/comparativa-flota")
def get_taller_comparativa_flota(
    year: int = Query(2026),
    dia: Optional[int] = Query(None),
    clasificacion: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    buses_res = db.execute(text("""
        SELECT id, n_bus, patente, marca, "a\u00f1o" AS anio, clasificacion
        FROM public.buses
        WHERE n_bus IS NOT NULL AND clasificacion IS NOT NULL
    """)).fetchall()

    def clean_brand(brand):
        if not brand:
            return "OTROS"
        b = str(brand).strip().upper()
        if "SCANIA" in b:
            return "SCANIA"
        if "VOLVO" in b:
            return "VOLVO"
        if "MERCEDES" in b or "MERCEDEZ" in b:
            return "MERCEDES"
        return b

    def clean_year(year_val):
        if not year_val:
            return "S/D"
        y_str = str(year_val).strip().split('.')[0]
        y_str = "".join([c for c in y_str if c.isdigit()])
        if not y_str:
            return "S/D"
        return y_str

    gastos_sql = """
        SELECT 
            c.id_bus1,
            EXTRACT(MONTH FROM COALESCE(c.fecha_compra, c.fecha_consumo))::int AS mes,
            SUM(c.total_c_i)::float AS gasto
        FROM public.consumos c
        LEFT JOIN public.objetos o ON o.id_objeto = c.id_objeto
        WHERE EXTRACT(YEAR FROM COALESCE(c.fecha_compra, c.fecha_consumo)) = :year
    """
    params = {"year": year}
    if dia is not None:
        gastos_sql += " AND EXTRACT(DAY FROM COALESCE(c.fecha_compra, c.fecha_consumo)) = :dia"
        params["dia"] = dia
    if clasificacion:
        gastos_sql += " AND COALESCE(o.clasificacion1, 'Sin clasificacion') = :clasificacion"
        params["clasificacion"] = clasificacion
        
    gastos_sql += " GROUP BY c.id_bus1, mes"
    gastos_res = db.execute(text(gastos_sql), params).fetchall()

    month_names = {
        1: "enero", 2: "febrero", 3: "marzo", 4: "abril", 5: "mayo", 6: "junio",
        7: "julio", 8: "agosto", 9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre"
    }

    active_months = sorted(list({row[1] for row in gastos_res if row[1] is not None}))
    if not active_months:
        active_months = [1, 2, 3, 4, 5]

    gasto_map = {}
    for row in gastos_res:
        bus_id = row[0]
        mes = row[1]
        gasto = row[2]
        if bus_id not in gasto_map:
            gasto_map[bus_id] = {}
        gasto_map[bus_id][mes] = gasto

    classifications_data = {
        "SANTIAGO": {"chart_data": [], "groups": {}},
        "RURAL": {"chart_data": [], "groups": {}},
        "INTERNACIONAL": {"chart_data": [], "groups": {}}
    }

    chart_totals = {
        "SANTIAGO": {m: 0.0 for m in active_months},
        "RURAL": {m: 0.0 for m in active_months},
        "INTERNACIONAL": {m: 0.0 for m in active_months}
    }

    for bus in buses_res:
        bus_id = bus[0]
        n_bus = bus[1]
        patente = bus[2]
        marca = clean_brand(bus[3])
        anio = clean_year(bus[4])
        clasif = str(bus[5]).strip().upper()

        if clasif not in classifications_data:
            continue

        bus_gastos = gasto_map.get(bus_id, {})
        monthly_data = {}
        total_gasto = 0.0
        for m in active_months:
            g = bus_gastos.get(m, 0.0)
            monthly_data[m] = g
            total_gasto += g
            chart_totals[clasif][m] += g

        group_key = f"{marca} {anio}"
        if group_key not in classifications_data[clasif]["groups"]:
            classifications_data[clasif]["groups"][group_key] = {
                "name": group_key,
                "brand": marca,
                "year": anio,
                "buses": []
            }
        
        classifications_data[clasif]["groups"][group_key]["buses"].append({
            "n_bus": n_bus,
            "patente": patente,
            "monthly": {month_names[m]: g for m, g in monthly_data.items()},
            "total": total_gasto
        })

    for clasif in classifications_data:
        groups_list = list(classifications_data[clasif]["groups"].values())
        
        def sort_key(g):
            y_val = 0
            try:
                y_val = int(g["year"])
            except ValueError:
                pass
            return (-y_val, g["brand"])
        groups_list.sort(key=sort_key)

        for g in groups_list:
            def bus_sort_key(b):
                try:
                    return int(b["n_bus"])
                except ValueError:
                    return 9999
            g["buses"].sort(key=bus_sort_key)

        classifications_data[clasif]["groups"] = groups_list
        classifications_data[clasif]["chart_data"] = [
            {"periodo": month_names[m], "gasto": chart_totals[clasif][m]}
            for m in active_months
        ]

    clasificaciones_res = db.execute(text("""
        SELECT DISTINCT COALESCE(clasificacion1, 'Sin clasificacion') AS clasificacion
        FROM public.objetos
        ORDER BY clasificacion
    """)).fetchall()
    clasificaciones = [c[0] for c in clasificaciones_res if c[0]]

    return {
        "months": [month_names[m] for m in active_months],
        "classifications": classifications_data,
        "catalogs": {
            "clasificaciones": clasificaciones
        }
    }


@router.post("/excel/upload")
def upload_taller_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Verificar extensión de archivo
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="El archivo debe ser un Excel (.xlsx o .xls)")
        
    try:
        # Leer hojas de Excel
        excel_data = pd.read_excel(file.file, sheet_name=None)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al leer el archivo Excel: {str(e)}")
        
    # Validar nombres de hojas (Objetos y Compras)
    sheet_names = list(excel_data.keys())
    objetos_sheet = None
    compras_sheet = None
    for name in sheet_names:
        if name.strip().lower() == "objetos":
            objetos_sheet = name
        elif name.strip().lower() == "compras":
            compras_sheet = name
            
    if not objetos_sheet or not compras_sheet:
        raise HTTPException(
            status_code=400, 
            detail=f"El archivo Excel debe contener las hojas 'Objetos' y 'Compras'. Encontradas: {', '.join(sheet_names)}"
        )
        
    try:
        # Procesar hoja "Objetos"
        df_objetos = excel_data[objetos_sheet]
        df_objetos.columns = [str(c).strip().lower() for c in df_objetos.columns]
        
        if 'id_objeto' not in df_objetos.columns:
            raise HTTPException(status_code=400, detail="La hoja 'Objetos' debe contener la columna 'id_objeto'")
            
        objetos_processed = 0
        objetos_created = 0
        objetos_updated = 0
        
        # Cargar objetos existentes en memoria para búsqueda rápida
        existing_objs = {obj.id_objeto: obj for obj in db.query(ObjetoModel).all()}
        
        for index, row in df_objetos.iterrows():
            id_obj_val = row['id_objeto']
            if pd.isna(id_obj_val):
                continue
                
            try:
                id_obj = int(float(id_obj_val))
            except ValueError:
                continue
                
            desc = str(row['descripcion']).strip() if 'descripcion' in row and not pd.isna(row['descripcion']) else None
            parte = str(row['parte']).strip() if 'parte' in row and not pd.isna(row['parte']) else None
            clas1 = str(row['clasificacion1']).strip() if 'clasificacion1' in row and not pd.isna(row['clasificacion1']) else None
            clas2 = str(row['clasificacion2']).strip() if 'clasificacion2' in row and not pd.isna(row['clasificacion2']) else None
            fab = str(row['fabricante']).strip() if 'fabricante' in row and not pd.isna(row['fabricante']) else None
            mod = str(row['modelo']).strip() if 'modelo' in row and not pd.isna(row['modelo']) else None
            
            objetos_processed += 1
            
            if id_obj in existing_objs:
                obj = existing_objs[id_obj]
                updated = False
                if obj.descripcion != desc:
                    obj.descripcion = desc
                    updated = True
                if obj.parte != parte:
                    obj.parte = parte
                    updated = True
                if obj.clasificacion1 != clas1:
                    obj.clasificacion1 = clas1
                    updated = True
                if obj.clasificacion2 != clas2:
                    obj.clasificacion2 = clas2
                    updated = True
                if obj.fabricante != fab:
                    obj.fabricante = fab
                    updated = True
                if obj.modelo != mod:
                    obj.modelo = mod
                    updated = True
                if updated:
                    objetos_updated += 1
            else:
                new_obj = ObjetoModel(
                    id_objeto=id_obj,
                    descripcion=desc,
                    parte=parte,
                    clasificacion1=clas1,
                    clasificacion2=clas2,
                    fabricante=fab,
                    modelo=mod
                )
                db.add(new_obj)
                existing_objs[id_obj] = new_obj
                objetos_created += 1
                
        # Flush para asegurar que los nuevos objetos tengan IDs listos para consumos
        db.flush()
        
        # Procesar hoja "Compras" (consumos)
        df_compras = excel_data[compras_sheet]
        df_compras.columns = [str(c).strip().lower() for c in df_compras.columns]
        
        valid_objeto_ids = set(existing_objs.keys())
        
        consumos_processed = 0
        consumos_created = 0
        consumos_updated = 0
        consumos_skipped = 0
        errors = []
        valid_bus_ids = {row[0] for row in db.execute(text("SELECT id FROM public.buses")).fetchall()}
        bus_n_to_id = {
            str(row[1]).strip(): row[0] 
            for row in db.execute(text("SELECT id, n_bus FROM public.buses WHERE n_bus IS NOT NULL")).fetchall()
        }
        
        # Cargar consumos existentes para prevenir duplicados por firmas/IDs
        has_id_col = 'id' in df_compras.columns
        existing_consumos_by_id = {}
        existing_consumos_by_sig = {}
        
        for c in db.query(ConsumoModel).all():
            existing_consumos_by_id[c.id] = c
            # Firma: (id_objeto, id_bus1, fecha_compra, total_c_i, n_factura, orden_compra)
            sig = (
                c.id_objeto,
                c.id_bus1,
                str(c.fecha_compra) if c.fecha_compra else "",
                round(float(c.total_c_i), 2) if c.total_c_i is not None else 0.0,
                str(c.n_factura).strip().lower() if c.n_factura else "",
                str(c.orden_compra).strip().lower() if c.orden_compra else ""
            )
            if sig not in existing_consumos_by_sig:
                existing_consumos_by_sig[sig] = c
            
        def clean_int(val):
            if pd.isna(val) or val == "" or str(val).strip().lower() == 'nan':
                return None
            try:
                return int(float(val))
            except (ValueError, TypeError):
                return None
                
        def clean_decimal(val):
            if pd.isna(val) or val == "" or str(val).strip().lower() == 'nan':
                return None
            try:
                return float(val)
            except (ValueError, TypeError):
                return None
                
        def clean_str(val, max_len=None):
            if pd.isna(val) or val == "" or str(val).strip().lower() == 'nan':
                return None
            s = str(val).strip()
            if max_len:
                return s[:max_len]
            return s
            
        def clean_date(val):
            if pd.isna(val) or val == "" or str(val).strip().lower() == 'nan':
                return None
            try:
                if isinstance(val, pd.Timestamp):
                    return val.date()
                d = pd.to_datetime(val)
                if not pd.isna(d):
                    return d.date()
            except Exception:
                pass
            return None

        def resolve_bus_id(val):
            if pd.isna(val) or val == "" or str(val).strip().lower() == 'nan':
                return None
            val_str = str(val).strip().split('.')[0]
            try:
                val_int = int(val_str)
                if val_int in valid_bus_ids:
                    return val_int
            except (ValueError, TypeError):
                pass
            if val_str in bus_n_to_id:
                return bus_n_to_id[val_str]
            return None

        for index, row in df_compras.iterrows():
            id_objeto_val = clean_int(row.get('id_objeto'))
            
            if id_objeto_val is not None and id_objeto_val not in valid_objeto_ids:
                errors.append(f"Fila {index+2}: id_objeto {id_objeto_val} no existe en la hoja de Objetos. Fila omitida.")
                consumos_skipped += 1
                continue
                
            row_id = clean_int(row.get('id')) if has_id_col else None
            
            raw_bus1 = row.get('id_bus1')
            id_bus1_val = resolve_bus_id(raw_bus1)
            if id_bus1_val is None and not pd.isna(raw_bus1) and str(raw_bus1).strip() != "" and str(raw_bus1).strip().lower() != 'nan':
                errors.append(f"Fila {index+2}: El id_bus1 ({raw_bus1}) no existe en la tabla de buses. Se guardó vacío.")

            raw_bus2 = row.get('id_bus2')
            id_bus2_val = resolve_bus_id(raw_bus2)
            if id_bus2_val is None and not pd.isna(raw_bus2) and str(raw_bus2).strip() != "" and str(raw_bus2).strip().lower() != 'nan':
                errors.append(f"Fila {index+2}: El id_bus2 ({raw_bus2}) no existe en la tabla de buses. Se guardó vacío.")

            raw_bus3 = row.get('id_bus3')
            id_bus3_val = resolve_bus_id(raw_bus3)
            if id_bus3_val is None and not pd.isna(raw_bus3) and str(raw_bus3).strip() != "" and str(raw_bus3).strip().lower() != 'nan':
                errors.append(f"Fila {index+2}: El id_bus3 ({raw_bus3}) no existe en la tabla de buses. Se guardó vacío.")
                
            fecha_compra_val = clean_date(row.get('fecha_compra'))
            total_c_i_val = clean_decimal(row.get('total_c_i'))
            n_factura_val = clean_str(row.get('n_factura'))
            orden_compra_val = clean_str(row.get('orden_compra'))
            
            fields = {
                "id_objeto": id_objeto_val,
                "id_bus1": id_bus1_val,
                "id_bus2": id_bus2_val,
                "id_bus3": id_bus3_val,
                "ciudad_consumo": clean_str(row.get('ciudad_consumo'), 100),
                "fecha_compra": fecha_compra_val,
                "orden_compra": orden_compra_val,
                "cantidad": clean_decimal(row.get('cantidad')),
                "neto": clean_decimal(row.get('neto')),
                "iva": clean_decimal(row.get('iva')),
                "c_iva": clean_decimal(row.get('c_iva')),
                "total_c_i": total_c_i_val,
                "destino": clean_str(row.get('destino'), 100),
                "fecha_consumo": clean_date(row.get('fecha_consumo')),
                "n_factura": n_factura_val,
                "comentario": clean_str(row.get('comentario'))
            }
            
            # Generar firma para el registro actual
            sig = (
                id_objeto_val,
                id_bus1_val,
                str(fecha_compra_val) if fecha_compra_val else "",
                round(float(total_c_i_val), 2) if total_c_i_val is not None else 0.0,
                str(n_factura_val).strip().lower() if n_factura_val else "",
                str(orden_compra_val).strip().lower() if orden_compra_val else ""
            )
            
            consumos_processed += 1
            
            # Buscar coincidencia
            consumo_existente = None
            if has_id_col and row_id is not None and row_id in existing_consumos_by_id:
                consumo_existente = existing_consumos_by_id[row_id]
            elif sig in existing_consumos_by_sig:
                consumo_existente = existing_consumos_by_sig[sig]
                
            if consumo_existente:
                # Actualizar existente
                for key, val in fields.items():
                    setattr(consumo_existente, key, val)
                consumos_updated += 1
            else:
                # Crear nuevo
                if has_id_col and row_id is not None:
                    new_consumo = ConsumoModel(id=row_id, **fields)
                else:
                    new_consumo = ConsumoModel(**fields)
                db.add(new_consumo)
                # Registrar en firmas locales para evitar duplicados en el mismo archivo
                existing_consumos_by_sig[sig] = new_consumo
                consumos_created += 1
                
        db.commit()
        
        return {
            "status": "success",
            "objetos": {
                "processed": objetos_processed,
                "created": objetos_created,
                "updated": objetos_updated
            },
            "compras": {
                "processed": consumos_processed,
                "created": consumos_created,
                "updated": consumos_updated,
                "skipped": consumos_skipped
            },
            "errors": errors[:50]
        }
        
    except Exception as e:
        db.rollback()
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error interno al sincronizar la base de datos: {str(e)}"
        )
