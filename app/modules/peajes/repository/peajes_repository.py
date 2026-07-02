from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, extract, desc, text, cast, String
from datetime import datetime
from typing import Any, Dict, List
import json
from app.modules.peajes.models.peajes_models import PeajeRegistro, PeajeRegistro2, Peaje, TSC, RazonSocial
from app.modules.viajes.models.entidades_model import BusesModel

EXCLUDED_PEAJE = "Sitio Web (nombre_peaje)"
EXCLUDED_BUS = "1018"

class PeajesRepository:
    @staticmethod
    def check_file_exists(db: Session, filename: str) -> bool:
        result = db.execute(
            text('SELECT 1 FROM raw."peajes_ruta_maipo" WHERE archivo = :filename LIMIT 1'),
            {"filename": filename}
        ).first()
        return result is not None

    @staticmethod
    def insert_ruta_maipo_transitos(db: Session, filename: str, rows: List[Dict[str, Any]]) -> int:
        if not rows:
            return 0

        # Determine origin based on filename
        origen = "RutaSur" if "transitos_" in filename.lower() else "Ruta del Maipo"

        # Pass 1: Parse and prepare all row data, collect dates
        parsed_items = []
        valid_dates = []

        for index, row in enumerate(rows, start=1):
            def find_val(candidates):
                for k, v in row.items():
                    k_clean = str(k).strip().lower().replace("_", "").replace(" ", "")
                    for cand in candidates:
                        if cand.lower().replace("_", "").replace(" ", "") == k_clean:
                            return v
                return None

            patente = find_val(["patente", "patent", "vehiculo", "vehículo", "placa"])
            fecha_val = find_val(["fecha", "date", "dia", "día", "fechatransito", "fechatránsito", "fechahora", "timestamp", "datetime"])
            hora_val = find_val(["hora", "time", "horatransito", "horatránsito", "fechahora", "timestamp", "datetime"])
            punto_cob = find_val(["plaza", "punto_cob", "punto_cobro", "peaje", "estacion", "estación", "punto", "nombrepeaje", "plazapeaje"])
            categoria = find_val(["tipovehiculo", "categoriadescripcion", "categoria", "categoría", "tipo", "clase", "categoriavehiculo"])
            monto_val = find_val(["monto", "valor", "tarifa", "costo", "precio", "montototal", "montodebito", "valorneto", "total"])
            nro_documento = find_val(["numerocomprobantefiscal", "nrodocumento", "numerodocumento", "ndocumento", "folio", "documento", "boleta", "factura", "ndoc", "numerodoc", "nrodoc"])

            fecha = None
            if fecha_val:
                try:
                    if isinstance(fecha_val, str):
                        fecha_str = fecha_val[:10]
                        for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
                            try:
                                fecha = datetime.strptime(fecha_str, fmt).date()
                                break
                            except ValueError:
                                pass
                    elif hasattr(fecha_val, "date"):
                        fecha = fecha_val.date()
                except Exception:
                    pass

            hora = None
            if hora_val:
                try:
                    if isinstance(hora_val, str):
                        if " " in hora_val:
                            hora_val = hora_val.split(" ")[-1]
                        elif "T" in hora_val:
                            hora_val = hora_val.split("T")[-1]
                        hora_str = hora_val[:8]
                        for fmt in ("%H:%M:%S", "%H:%M"):
                            try:
                                hora = datetime.strptime(hora_str, fmt).time()
                                break
                            except ValueError:
                                pass
                    elif hasattr(hora_val, "time"):
                        hora = hora_val.time()
                except Exception:
                    pass

            monto = None
            if monto_val is not None:
                try:
                    if isinstance(monto_val, (int, float)):
                        monto = float(monto_val)
                    else:
                        monto_str = str(monto_val).replace("$", "").strip()
                        if "," in monto_str and "." in monto_str:
                            monto_str = monto_str.replace(".", "").replace(",", ".")
                        elif "," in monto_str:
                            monto_str = monto_str.replace(",", ".")
                        elif "." in monto_str:
                            parts = monto_str.split(".")
                            if len(parts[-1]) == 3:
                                monto_str = monto_str.replace(".", "")
                        monto = float(monto_str)
                except Exception:
                    pass

            if patente is not None:
                patente = str(patente).strip().upper().replace(" ", "").replace("-", "")

            if nro_documento is not None:
                nro_doc_str = str(nro_documento).strip()
                if nro_doc_str.lower() in ("nan", "none", "null", ""):
                    nro_documento = None
                else:
                    nro_documento = nro_doc_str

            if fecha:
                valid_dates.append(fecha)

            parsed_items.append({
                "index": index,
                "patente": patente,
                "fecha": fecha,
                "hora": hora,
                "punto_cob": str(punto_cob).strip() if punto_cob is not None else None,
                "categoria": str(categoria).strip() if categoria is not None else None,
                "monto": monto,
                "nro_documento": nro_documento,
            })

        # Fetch existing transits in date range from DB
        existing_set = set()
        if valid_dates:
            min_date = min(valid_dates)
            max_date = max(valid_dates)
            
            db_results = db.execute(
                text("""
                    SELECT patente, fecha, hora, punto_cob, monto 
                    FROM raw."peajes_Ruta_Maipo"
                    WHERE fecha >= :min_date AND fecha <= :max_date
                """),
                {"min_date": min_date, "max_date": max_date}
            ).fetchall()
            
            for r in db_results:
                patente_key = str(r.patente).strip().upper().replace(" ", "").replace("-", "") if r.patente else None
                punto_cob_key = str(r.punto_cob).strip() if r.punto_cob else None
                monto_key = round(float(r.monto), 2) if r.monto is not None else None
                existing_set.add((patente_key, r.fecha, r.hora, punto_cob_key, monto_key))

        # Pass 2: Deduplicate in memory and collect records for bulk insertion
        to_insert = []
        for item in parsed_items:
            patente = item["patente"]
            fecha = item["fecha"]
            hora = item["hora"]
            punto_cob = item["punto_cob"]
            monto = item["monto"]
            
            monto_key = round(float(monto), 2) if monto is not None else None
            key = (patente, fecha, hora, punto_cob, monto_key)
            
            if key in existing_set:
                continue
                
            to_insert.append({
                "archivo": filename,
                "fila_numero": item["index"],
                "origen": origen,
                "fecha_subida": datetime.now(),
                "patente": patente,
                "fecha": fecha,
                "hora": hora,
                "punto_cob": punto_cob,
                "categoria": item["categoria"],
                "monto": monto,
                "nro_documento": item["nro_documento"],
            })

        # Perform dynamic multi-row insert in a single transaction round-trip
        if to_insert:
            values_placeholders = []
            params = {}
            for idx, item in enumerate(to_insert):
                values_placeholders.append(f"""(
                    :archivo_{idx}, :fila_numero_{idx}, :origen_{idx}, :fecha_subida_{idx},
                    :patente_{idx}, :fecha_{idx}, :hora_{idx}, :punto_cob_{idx},
                    :categoria_{idx}, :monto_{idx}, :nro_documento_{idx}
                )""")
                params[f"archivo_{idx}"] = item["archivo"]
                params[f"fila_numero_{idx}"] = item["fila_numero"]
                params[f"origen_{idx}"] = item["origen"]
                params[f"fecha_subida_{idx}"] = item["fecha_subida"]
                params[f"patente_{idx}"] = item["patente"]
                params[f"fecha_{idx}"] = item["fecha"]
                params[f"hora_{idx}"] = item["hora"]
                params[f"punto_cob_{idx}"] = item["punto_cob"]
                params[f"categoria_{idx}"] = item["categoria"]
                params[f"monto_{idx}"] = item["monto"]
                params[f"nro_documento_{idx}"] = item["nro_documento"]

            sql = f"""
                INSERT INTO raw."peajes_Ruta_Maipo"
                    (archivo, fila_numero, origen, fecha_subida, patente, fecha, hora, punto_cob, categoria, monto, nro_documento)
                VALUES
                    {",".join(values_placeholders)}
            """
            db.execute(text(sql), params)
            
        db.commit()
        return len(to_insert)

    @staticmethod
    def get_peajes(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Peaje).filter(Peaje.nombre_peaje != EXCLUDED_PEAJE).offset(skip).limit(limit).all()

    @staticmethod
    def get_registros(db: Session, anio: int = None, mes: int = None, empresa_id: int = None, concesionaria: str = None, skip: int = 0, limit: int = 100):
        filters = [
            Peaje.nombre_peaje != EXCLUDED_PEAJE,
            BusesModel.n_bus != EXCLUDED_BUS
        ]
        if anio:
            filters.append(extract('year', PeajeRegistro.fecha) == anio)
        if mes:
            filters.append(extract('month', PeajeRegistro.fecha) == mes)
        if empresa_id:
            filters.append(TSC.empresa == empresa_id)
        if concesionaria:
            filters.append(Peaje.Concesion == concesionaria)

        return db.query(PeajeRegistro)\
            .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
            .join(TSC, PeajeRegistro.tsc_info)\
            .join(BusesModel, TSC.id_bus == BusesModel.id)\
            .filter(*filters)\
            .options(joinedload(PeajeRegistro.peaje_info), joinedload(PeajeRegistro.tsc_info))\
            .order_by(PeajeRegistro.fecha.desc(), PeajeRegistro.hora.desc())\
            .offset(skip).limit(limit).all()

    @staticmethod
    def get_registros2(db: Session, skip: int = 0, limit: int = 100):
        return db.query(PeajeRegistro2)\
            .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
            .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
            .filter(Peaje.nombre_peaje != EXCLUDED_PEAJE)\
            .filter(BusesModel.n_bus != EXCLUDED_BUS)\
            .options(joinedload(PeajeRegistro2.peaje_info), joinedload(PeajeRegistro2.tsc_info))\
            .offset(skip).limit(limit).all()

    @staticmethod
    def get_tsc(db: Session, skip: int = 0, limit: int = 100):
        return db.query(TSC).offset(skip).limit(limit).all()

    @staticmethod
    def get_tsc_by_id(db: Session, id_tarjeta: int):
        return db.query(TSC).filter(TSC.id_tarjeta == id_tarjeta).first()

    @staticmethod
    def get_empresas(db: Session, anio: int = None, mes: int = None):
        if anio is None:
            from datetime import datetime
            anio = datetime.now().year

        filters_r1 = [
            Peaje.nombre_peaje != EXCLUDED_PEAJE,
            BusesModel.n_bus != EXCLUDED_BUS,
            extract('year', PeajeRegistro.fecha) == anio
        ]
        filters_r2 = [
            Peaje.nombre_peaje != EXCLUDED_PEAJE,
            BusesModel.n_bus != EXCLUDED_BUS,
            extract('year', PeajeRegistro2.fecha) == anio
        ]

        if mes:
            filters_r1.append(extract('month', PeajeRegistro.fecha) == mes)
            filters_r2.append(extract('month', PeajeRegistro2.fecha) == mes)

        empresas_r1 = db.query(RazonSocial.id, RazonSocial.empresa, RazonSocial.rut)\
            .join(TSC, TSC.empresa == RazonSocial.id)\
            .join(PeajeRegistro, PeajeRegistro.tsc == cast(TSC.id_tarjeta, String))\
            .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
            .join(BusesModel, TSC.id_bus == BusesModel.id)\
            .filter(*filters_r1)\
            .group_by(RazonSocial.id, RazonSocial.empresa, RazonSocial.rut)\
            .all()

        empresas_r2 = db.query(RazonSocial.id, RazonSocial.empresa, RazonSocial.rut)\
            .join(PeajeRegistro2, PeajeRegistro2.empresa == RazonSocial.id)\
            .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
            .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
            .filter(*filters_r2)\
            .group_by(RazonSocial.id, RazonSocial.empresa, RazonSocial.rut)\
            .all()

        empresas_map = {
            empresa_id: {"id": empresa_id, "nombre": nombre, "rut": rut}
            for empresa_id, nombre, rut in empresas_r1 + empresas_r2
            if empresa_id and nombre
        }

        return sorted(empresas_map.values(), key=lambda empresa: empresa["nombre"])

    @staticmethod
    def get_stats(db: Session, anio: int = None, mes: int = None, empresa_id: int = None, concesionaria: str = None):
        try:
            if anio is None:
                from datetime import datetime
                anio = datetime.now().year

            # Filtros base para R1
            filters_r1 = [
                Peaje.nombre_peaje != EXCLUDED_PEAJE,
                BusesModel.n_bus != EXCLUDED_BUS,
                extract('year', PeajeRegistro.fecha) == anio
            ]
            # Filtros base para R2
            filters_r2 = [
                Peaje.nombre_peaje != EXCLUDED_PEAJE,
                BusesModel.n_bus != EXCLUDED_BUS,
                extract('year', PeajeRegistro2.fecha) == anio
            ]
            
            if mes:
                filters_r1.append(extract('month', PeajeRegistro.fecha) == mes)
                filters_r2.append(extract('month', PeajeRegistro2.fecha) == mes)
            if empresa_id:
                filters_r1.append(TSC.empresa == empresa_id)
                filters_r2.append(PeajeRegistro2.empresa == empresa_id)
            if concesionaria:
                filters_r1.append(Peaje.Concesion == concesionaria)
                filters_r2.append(Peaje.Concesion == concesionaria)

            # 1. Totales
            t1 = db.query(func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .filter(*filters_r1).scalar() or 0

            t2 = db.query(func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .filter(*filters_r2).scalar() or 0
            
            total_gastos = float(t1) + float(t2)

            # 2. Por Mes
            m_expr1 = extract('month', PeajeRegistro.fecha).label('mes')
            a_expr1 = extract('year', PeajeRegistro.fecha).label('anio')
            res_m1 = db.query(m_expr1, a_expr1, func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .filter(*filters_r1).group_by(m_expr1, a_expr1).all()

            m_expr2 = extract('month', PeajeRegistro2.fecha).label('mes')
            a_expr2 = extract('year', PeajeRegistro2.fecha).label('anio')
            res_m2 = db.query(m_expr2, a_expr2, func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .filter(*filters_r2).group_by(m_expr2, a_expr2).all()

            meses_map = {}
            for r in res_m1 + res_m2:
                k = (int(r[0] or 0), int(r[1] or 0))
                if k[0] > 0: meses_map[k] = meses_map.get(k, 0) + float(r[2] or 0)
            
            gasto_por_mes = [{"mes": k[0], "anio": k[1], "monto": v} for k, v in meses_map.items()]
            gasto_por_mes.sort(key=lambda x: (x['anio'], x['mes']))

            # 3. Por Empresa
            e_r1 = db.query(RazonSocial.empresa, func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .join(RazonSocial, TSC.empresa == RazonSocial.id)\
                .filter(*filters_r1).group_by(RazonSocial.empresa).all()
            
            e_r2 = db.query(RazonSocial.empresa, func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .join(RazonSocial, PeajeRegistro2.empresa == RazonSocial.id)\
                .filter(*filters_r2).group_by(RazonSocial.empresa).all()
            
            emp_map = {}
            for r in e_r1 + e_r2:
                if r[0]: emp_map[r[0]] = emp_map.get(r[0], 0) + float(r[1] or 0)
            gasto_por_empresa = [{"empresa": k, "monto": v} for k, v in emp_map.items()]

            # 3b. Mes y Empresa
            me_r1 = db.query(m_expr1, a_expr1, RazonSocial.empresa, func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .join(RazonSocial, TSC.empresa == RazonSocial.id)\
                .filter(*filters_r1).group_by(m_expr1, a_expr1, RazonSocial.empresa).all()

            me_r2 = db.query(m_expr2, a_expr2, RazonSocial.empresa, func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .join(RazonSocial, PeajeRegistro2.empresa == RazonSocial.id)\
                .filter(*filters_r2).group_by(m_expr2, a_expr2, RazonSocial.empresa).all()

            me_map = {}
            for r in me_r1 + me_r2:
                k = (int(r[0] or 0), int(r[1] or 0), str(r[2] or "Sin Empresa"))
                if k[0] > 0: me_map[k] = me_map.get(k, 0) + float(r[3] or 0)
            
            gasto_por_mes_empresa = [{"mes": k[0], "anio": k[1], "empresa": k[2], "monto": v} for k, v in me_map.items()]
            gasto_por_mes_empresa.sort(key=lambda x: (x['anio'], x['mes']))

            # 4. Top Peajes
            tp_r1 = db.query(Peaje.nombre_peaje, func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .filter(*filters_r1).group_by(Peaje.nombre_peaje).all()
            
            tp_r2 = db.query(Peaje.nombre_peaje, func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .filter(*filters_r2).group_by(Peaje.nombre_peaje).all()
            
            tp_map = {}
            for r in tp_r1 + tp_r2:
                if r[0]: tp_map[r[0]] = tp_map.get(r[0], 0) + float(r[1] or 0)
            top_peajes = sorted([{"peaje": k, "monto": v} for k, v in tp_map.items()], key=lambda x: x['monto'], reverse=True)[:10]

            # 5. Top Buses
            tb_r1 = db.query(BusesModel.n_bus, func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .filter(*filters_r1).group_by(BusesModel.n_bus).all()
            
            tb_r2 = db.query(BusesModel.n_bus, func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .filter(*filters_r2).group_by(BusesModel.n_bus).all()
            
            tb_map = {}
            for r in tb_r1 + tb_r2:
                if r[0]: tb_map[r[0]] = tb_map.get(r[0], 0) + float(r[1] or 0)
            top_buses = sorted([{"n_bus": k, "monto": v} for k, v in tb_map.items()], key=lambda x: x['monto'], reverse=True)[:10]

            # 6. Gasto por Concesionaria
            gc_r1 = db.query(Peaje.Concesion, func.sum(PeajeRegistro.monto_total))\
                .join(Peaje, PeajeRegistro.id_peaje == Peaje.id)\
                .join(TSC, PeajeRegistro.tsc_info)\
                .join(BusesModel, TSC.id_bus == BusesModel.id)\
                .filter(*filters_r1).group_by(Peaje.Concesion).all()
            
            gc_r2 = db.query(Peaje.Concesion, func.sum(PeajeRegistro2.monto))\
                .join(Peaje, PeajeRegistro2.id_peaje == Peaje.id)\
                .join(BusesModel, PeajeRegistro2.id_bus == BusesModel.id)\
                .filter(*filters_r2).group_by(Peaje.Concesion).all()
            
            gc_map = {}
            for r in gc_r1 + gc_r2:
                concesion_name = str(r[0] or "Sin Concesionaria").strip().upper()
                gc_map[concesion_name] = gc_map.get(concesion_name, 0) + float(r[1] or 0)
            
            gasto_por_concesionaria = [{"concesionaria": k, "monto": v} for k, v in gc_map.items()]
            gasto_por_concesionaria.sort(key=lambda x: x['monto'], reverse=True)

            return {
                "total_gastos": total_gastos,
                "promedio_mensual": total_gastos / len(gasto_por_mes) if gasto_por_mes else 0,
                "gasto_por_mes": gasto_por_mes,
                "gasto_por_empresa": gasto_por_empresa,
                "gasto_por_mes_empresa": gasto_por_mes_empresa,
                "top_peajes": top_peajes,
                "top_buses": top_buses,
                "gasto_por_concesionaria": gasto_por_concesionaria
            }
        except Exception as e:
            print(f"CRITICAL ERROR IN PEAJES STATS: {str(e)}")
            import traceback
            traceback.print_exc()
            raise e

    @staticmethod
    def upload_peajes_raw(db: Session, file_content: bytes, filename: str) -> dict:
        # 1. Asegurar la creación del esquema y de la tabla
        db.execute(text("CREATE SCHEMA IF NOT EXISTS raw;"))
        db.execute(text("""
            CREATE TABLE IF NOT EXISTS raw.peaje_raw_tag (
                id BIGSERIAL PRIMARY KEY,
                nombre TEXT,
                rut TEXT,
                n_factura_boleta TEXT,
                patente TEXT,
                portico TEXT,
                eje TEXT,
                lugar TEXT,
                fecha DATE,
                hora TIME,
                tipo_tarifa TEXT,
                monto NUMERIC(10, 2),
                archivo TEXT,
                fecha_importacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                origen TEXT DEFAULT 'tag'
            );
        """))
        db.commit()

        # 2. Check if the UNIQUE constraint already exists
        constraint_exists = db.execute(text("""
            SELECT 1 FROM pg_constraint WHERE conname = 'unique_transit_tag'
        """)).scalar()

        if not constraint_exists:
            # Limpiar duplicados físicos pre-existentes para poder aplicar la restricción UNIQUE
            db.execute(text("""
                DELETE FROM raw.peaje_raw_tag a USING raw.peaje_raw_tag b 
                WHERE a.id > b.id 
                  AND a.rut = b.rut 
                  AND a.patente = b.patente 
                  AND a.fecha = b.fecha 
                  AND a.hora = b.hora 
                  AND a.portico = b.portico;
            """))
            db.commit()

            # Intentar crear la restricción UNIQUE para evitar duplicados en futuras cargas
            try:
                db.execute(text("""
                    ALTER TABLE raw.peaje_raw_tag 
                    ADD CONSTRAINT unique_transit_tag UNIQUE (rut, patente, fecha, hora, portico);
                """))
                db.commit()
            except Exception:
                db.rollback() # Ya existía el constraint o falló tolerantemente

        # 4. Parse content
        import csv
        import io
        import datetime
        import pandas as pd

        def parse_date_safely(date_str):
            date_str = str(date_str).strip()
            for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y'):
                try:
                    return datetime.datetime.strptime(date_str, fmt).date()
                except ValueError:
                    pass
            return None

        def parse_time_safely(time_str):
            time_str = str(time_str).strip()
            for fmt in ('%H:%M:%S', '%H:%M'):
                try:
                    return datetime.datetime.strptime(time_str, fmt).time()
                except ValueError:
                    pass
            return None

        values = []
        seen_keys = set()
        now = datetime.datetime.now()

        # Check if file is Excel
        is_excel = filename.lower().endswith(('.xlsx', '.xls'))
        
        if is_excel:
            df = pd.read_excel(io.BytesIO(file_content))
            for index, row in df.iterrows():
                row_list = list(row)
                if len(row_list) < 11:
                    continue
                nombre = str(row_list[0]).strip()
                rut = str(row_list[1]).strip()
                n_factura_boleta = str(row_list[2]).strip()
                patente = str(row_list[3]).strip()
                portico = str(row_list[4]).strip()
                eje = str(row_list[5]).strip()
                lugar = str(row_list[6]).strip()
                
                fecha_parsed = parse_date_safely(row_list[7])
                hora_parsed = parse_time_safely(row_list[8])
                if not fecha_parsed or not hora_parsed:
                    continue
                
                tipo_tarifa = str(row_list[9]).strip()
                
                # Monto parsing
                monto_str = str(row_list[10]).strip().replace(".", "").replace(",", ".")
                try:
                    monto = float(monto_str)
                except ValueError:
                    monto = 0.0

                key = (rut, patente, fecha_parsed.isoformat(), hora_parsed.isoformat(), portico)
                if key in seen_keys:
                    continue
                seen_keys.add(key)

                values.append({
                    "nombre": nombre, "rut": rut, "n_factura_boleta": n_factura_boleta,
                    "patente": patente, "portico": portico, "eje": eje, "lugar": lugar,
                    "fecha": fecha_parsed, "hora": hora_parsed, "tipo_tarifa": tipo_tarifa, "monto": monto,
                    "archivo": filename, "fecha_importacion": now, "origen": 'tag'
                })
        else:
            # Parse CSV
            try:
                decoded = file_content.decode('utf-8', errors='ignore')
            except Exception:
                decoded = file_content.decode('latin-1', errors='ignore')

            first_line = decoded.split('\n')[0] if decoded else ''
            delimiter = ';' if ';' in first_line else ','
            
            f = io.StringIO(decoded)
            reader = csv.reader(f, delimiter=delimiter)
            
            try:
                headers = next(reader)
            except StopIteration:
                headers = []

            for row in reader:
                if not row or len(row) < 11:
                    continue
                nombre = row[0].strip()
                rut = row[1].strip()
                n_factura_boleta = row[2].strip()
                patente = row[3].strip()
                portico = row[4].strip()
                eje = row[5].strip()
                lugar = row[6].strip()
                
                fecha_parsed = parse_date_safely(row[7])
                hora_parsed = parse_time_safely(row[8])
                if not fecha_parsed or not hora_parsed:
                    continue
                    
                tipo_tarifa = row[9].strip()
                monto_str = row[10].strip().replace(".", "").replace(",", ".")
                try:
                    monto = float(monto_str)
                except ValueError:
                    monto = 0.0

                key = (rut, patente, fecha_parsed.isoformat(), hora_parsed.isoformat(), portico)
                if key in seen_keys:
                    continue
                seen_keys.add(key)

                values.append({
                    "nombre": nombre, "rut": rut, "n_factura_boleta": n_factura_boleta,
                    "patente": patente, "portico": portico, "eje": eje, "lugar": lugar,
                    "fecha": fecha_parsed, "hora": hora_parsed, "tipo_tarifa": tipo_tarifa, "monto": monto,
                    "archivo": filename, "fecha_importacion": now, "origen": 'tag'
                })

        # 5. Ingesta masiva optimizada para producción (múltiples filas por consulta)
        inserted_count = 0
        if values:
            batch_size = 3000
            for i in range(0, len(values), batch_size):
                batch = values[i:i+batch_size]
                
                value_clauses = []
                params = {}
                for idx, val in enumerate(batch):
                    clause = f"""(
                        :nombre_{idx}, :rut_{idx}, :n_factura_boleta_{idx}, :patente_{idx}, 
                        :portico_{idx}, :eje_{idx}, :lugar_{idx}, :fecha_{idx}, :hora_{idx}, 
                        :tipo_tarifa_{idx}, :monto_{idx}, :archivo_{idx}, :fecha_importacion_{idx}, :origen_{idx}
                    )"""
                    value_clauses.append(clause)
                    
                    params[f"nombre_{idx}"] = val["nombre"]
                    params[f"rut_{idx}"] = val["rut"]
                    params[f"n_factura_boleta_{idx}"] = val["n_factura_boleta"]
                    params[f"patente_{idx}"] = val["patente"]
                    params[f"portico_{idx}"] = val["portico"]
                    params[f"eje_{idx}"] = val["eje"]
                    params[f"lugar_{idx}"] = val["lugar"]
                    params[f"fecha_{idx}"] = val["fecha"]
                    params[f"hora_{idx}"] = val["hora"]
                    params[f"tipo_tarifa_{idx}"] = val["tipo_tarifa"]
                    params[f"monto_{idx}"] = val["monto"]
                    params[f"archivo_{idx}"] = val["archivo"]
                    params[f"fecha_importacion_{idx}"] = val["fecha_importacion"]
                    params[f"origen_{idx}"] = val["origen"]
                
                sql = text(f"""
                    INSERT INTO raw.peaje_raw_tag (
                        nombre, rut, n_factura_boleta, patente, portico, eje, lugar, fecha, hora, tipo_tarifa, monto, archivo, fecha_importacion, origen
                    ) VALUES {", ".join(value_clauses)}
                    ON CONFLICT (rut, patente, fecha, hora, portico) DO NOTHING;
                """)
                db.execute(sql, params)
                db.commit()
            inserted_count = len(values)

        return {
            "processed": len(values),
            "filename": filename,
            "status": "success"
        }
