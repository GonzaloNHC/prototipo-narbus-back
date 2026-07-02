from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, extract, desc, text, cast, String
from app.modules.peajes.models.peajes_models import PeajeRegistro, PeajeRegistro2, Peaje, TSC, RazonSocial
from app.modules.viajes.models.entidades_model import BusesModel

EXCLUDED_PEAJE = "Sitio Web (nombre_peaje)"
EXCLUDED_BUS = "1018"

class PeajesRepository:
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
