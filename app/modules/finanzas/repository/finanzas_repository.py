from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, inspect, text
from app.modules.finanzas.models.finanzas_models import EmpresaRaw, InformeAnalisisMensual
from typing import List, Optional, Dict, Any
from datetime import date, datetime

class FinanzasRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_empresas(self):
        return self.db.query(EmpresaRaw).all()

    def _map_to_response(self, m: InformeAnalisisMensual) -> dict:
        return {
            "id": m.id_movimiento,
            "empresa_id": m.empresa_id,
            "fecha": m.fecha,
            "numero": str(m.numero) if m.numero is not None else None,
            "tipo": m.tipo,
            "descripcion": m.descripcion,
            "comentario": m.comentario,
            "debito": m.cargo or 0,
            "credito": m.abono or 0,
            "deudor": m.saldo if m.saldo and m.saldo > 0 else 0,
            "acreedor": abs(m.saldo) if m.saldo and m.saldo < 0 else 0,
            "fecha_importacion": m.fecha_subida,
            "cuenta_contable": m.cuenta or "N/A",
            "empresa": m.empresa
        }

    def _public_table_name(self, candidates: List[str]) -> Optional[str]:
        inspector = inspect(self.db.bind)
        public_tables = set(inspector.get_table_names(schema="public"))
        return next((name for name in candidates if name in public_tables), None)

    def _map_public_financial_row(self, row: Dict[str, Any], default_cuenta: str = "N/A") -> dict:
        return {
            "id": row.get("id"),
            "empresa_id": row.get("empresa_id"),
            "fecha": row.get("fecha"),
            "numero": str(row.get("numero")) if row.get("numero") is not None else None,
            "tipo": row.get("tipo"),
            "descripcion": row.get("descripcion"),
            "comentario": row.get("comentario"),
            "debito": row.get("debito") or 0,
            "credito": row.get("credito") or 0,
            "deudor": row.get("deudor") or 0,
            "acreedor": row.get("acreedor") or 0,
            "fecha_importacion": row.get("fecha_importacion") or datetime.now(),
            "cuenta_contable": row.get("cuenta_contable") or default_cuenta,
            "empresa": None,
        }

    def _get_public_financial_records(
        self,
        table_candidates: List[str],
        empresa_id: Optional[int] = None,
        default_cuenta: str = "N/A",
    ) -> Optional[List[dict]]:
        table_name = self._public_table_name(table_candidates)
        if not table_name:
            return None

        columns = {column["name"] for column in inspect(self.db.bind).get_columns(table_name, schema="public")}
        select_parts = []
        for column in [
            "id", "empresa_id", "fecha", "numero", "tipo", "descripcion",
            "comentario", "debito", "credito", "deudor", "acreedor",
            "fecha_importacion", "cuenta_contable",
        ]:
            if column in columns:
                select_parts.append(f't.{self._quote_identifier(column)} AS {self._quote_identifier(column)}')
            elif column == "fecha_importacion" and "created_at" in columns:
                select_parts.append(f't.{self._quote_identifier("created_at")} AS {self._quote_identifier(column)}')
            else:
                select_parts.append(f'NULL AS {self._quote_identifier(column)}')

        sql = f"SELECT {', '.join(select_parts)} FROM public.{self._quote_identifier(table_name)} t"
        params: Dict[str, Any] = {}
        if empresa_id is not None and "empresa_id" in columns:
            sql += " WHERE t.empresa_id = :empresa_id"
            params["empresa_id"] = empresa_id
        order_parts = []
        if "fecha" in columns:
            order_parts.append("t.fecha DESC NULLS LAST")
        if "id" in columns:
            order_parts.append("t.id DESC NULLS LAST")
        if order_parts:
            sql += f" ORDER BY {', '.join(order_parts)}"

        rows = self.db.execute(text(sql), params).mappings().all()
        return [self._map_public_financial_row(dict(row), default_cuenta) for row in rows]

    def get_caja_registros(self, empresa_id: Optional[int] = None) -> List[dict]:
        public_records = self._get_public_financial_records(["cajas", "caja"], empresa_id, "Caja")
        if public_records is not None:
            return public_records

        query = self.db.query(InformeAnalisisMensual).options(joinedload(InformeAnalisisMensual.empresa))
        if empresa_id:
            query = query.filter(InformeAnalisisMensual.empresa_id == empresa_id)
        
        # Remover espacios para comparar código exacto
        cuenta_limpia = func.replace(InformeAnalisisMensual.cuenta, ' ', '')
        query = query.filter(cuenta_limpia == '1110101001')
        
        return [self._map_to_response(m) for m in query.all()]

    def get_fondo_registros(self, empresa_id: Optional[int] = None) -> List[dict]:
        query = self.db.query(InformeAnalisisMensual).options(joinedload(InformeAnalisisMensual.empresa))
        if empresa_id:
            query = query.filter(InformeAnalisisMensual.empresa_id == empresa_id)
            
        cuenta_limpia = func.replace(InformeAnalisisMensual.cuenta, ' ', '')
        query = query.filter(cuenta_limpia == '1110101005')
        
        return [self._map_to_response(m) for m in query.all()]

    def get_bancos_registros(self, empresa_id: Optional[int] = None) -> List[dict]:
        public_records = self._get_public_financial_records(["bancos", "banco"], empresa_id, "Banco")
        if public_records is not None:
            return public_records

        query = self.db.query(InformeAnalisisMensual).options(joinedload(InformeAnalisisMensual.empresa))
        if empresa_id:
            query = query.filter(InformeAnalisisMensual.empresa_id == empresa_id)
            
        cuenta_limpia = func.replace(InformeAnalisisMensual.cuenta, ' ', '')
        query = query.filter(cuenta_limpia.in_([
            '1110102001', '1110102004', '1110102005', 
            '1110102006', '1110102007', '1110102008'
        ]))
        
        return [self._map_to_response(m) for m in query.all()]

    def get_otros_registros(self, empresa_id: Optional[int] = None) -> List[dict]:
        query = self.db.query(InformeAnalisisMensual).options(joinedload(InformeAnalisisMensual.empresa))
        if empresa_id:
            query = query.filter(InformeAnalisisMensual.empresa_id == empresa_id)
            
        cuenta_limpia = func.replace(InformeAnalisisMensual.cuenta, ' ', '')
        # Excluir cuentas de Caja, Fondos y Bancos
        query = query.filter(
            ~cuenta_limpia.in_([
                '1110101001', '1110101005',
                '1110102001', '1110102004', '1110102005', 
                '1110102006', '1110102007', '1110102008'
            ]),
            ~InformeAnalisisMensual.tipo.ilike('%egreso%')
        )
        
        return [self._map_to_response(m) for m in query.all()]

    def update_otros(self, otros_id: int, update_data: dict):
        db_obj = self.db.query(InformeAnalisisMensual).filter(InformeAnalisisMensual.id_movimiento == otros_id).first()
        if not db_obj: return None
        return self._update_and_map(db_obj, update_data)

    def get_gastos(self, empresa_id: Optional[int] = None, fecha_inicio: Optional[date] = None, fecha_fin: Optional[date] = None) -> List[dict]:
        query = self.db.query(InformeAnalisisMensual).options(joinedload(InformeAnalisisMensual.empresa))
        if empresa_id:
            query = query.filter(InformeAnalisisMensual.empresa_id == empresa_id)
            
        query = query.filter(InformeAnalisisMensual.tipo.ilike('%egreso%'))
        
        if fecha_inicio:
            query = query.filter(InformeAnalisisMensual.fecha >= fecha_inicio)
        if fecha_fin:
            query = query.filter(InformeAnalisisMensual.fecha <= fecha_fin)
        
        return [self._map_to_response(m) for m in query.all()]

    def _quote_identifier(self, identifier: str) -> str:
        return f'"{identifier.replace(chr(34), chr(34) + chr(34))}"'

    def _find_sibus_gastos_ingresos_table(self):
        inspector = inspect(self.db.bind)
        for schema in ("public", "raw", None):
            if "sibus_gastos_ingresos" in inspector.get_table_names(schema=schema):
                columns = inspector.get_columns("sibus_gastos_ingresos", schema=schema)
                return schema, [column["name"] for column in columns]
        return None, []

    def _find_column(self, columns: List[str], candidates: List[str]) -> Optional[str]:
        columns_by_lower = {column.lower(): column for column in columns}
        for candidate in candidates:
            column = columns_by_lower.get(candidate.lower())
            if column:
                return column
        return None

    def get_sibus_gastos_ingresos(
        self,
        empresa_id: Optional[int] = None,
        fecha_inicio: Optional[date] = None,
        fecha_fin: Optional[date] = None,
        tipo: Optional[str] = None,
        solo_gastos: bool = False,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        schema, columns = self._find_sibus_gastos_ingresos_table()
        if not columns:
            return []

        table_name = self._quote_identifier("sibus_gastos_ingresos")
        if schema:
            table_name = f"{self._quote_identifier(schema)}.{table_name}"

        fecha_column = self._find_column(columns, [
            "fecha_consulta", "fecha", "fecha_gasto", "fecha_movimiento", "fecha_documento",
            "fecha_emision", "fecha_venta", "created_at",
        ])
        tipo_column = self._find_column(columns, ["tipo", "tipo_movimiento", "categoria", "clase"])
        empresa_column = self._find_column(columns, ["empresa_id", "id_empresa"])

        filters = []
        params: Dict[str, Any] = {"offset": max(offset, 0)}
        limit_clause = ""
        if limit is not None:
            params["limit"] = max(limit, 1)
            limit_clause = " LIMIT :limit"

        if empresa_id is not None and empresa_column:
            filters.append(f"{self._quote_identifier(empresa_column)} = :empresa_id")
            params["empresa_id"] = empresa_id
        if fecha_inicio and fecha_column:
            filters.append(f"{self._quote_identifier(fecha_column)} >= :fecha_inicio")
            params["fecha_inicio"] = fecha_inicio
        if fecha_fin and fecha_column:
            filters.append(f"{self._quote_identifier(fecha_column)} <= :fecha_fin")
            params["fecha_fin"] = fecha_fin
        if tipo and tipo_column:
            filters.append(f"{self._quote_identifier(tipo_column)} ILIKE :tipo")
            params["tipo"] = f"%{tipo}%"
        elif solo_gastos and tipo_column:
            filters.append(
                f"({self._quote_identifier(tipo_column)} ILIKE :tipo_gasto "
                f"OR {self._quote_identifier(tipo_column)} ILIKE :tipo_egreso)"
            )
            params["tipo_gasto"] = "%gasto%"
            params["tipo_egreso"] = "%egreso%"

        where_clause = f" WHERE {' AND '.join(filters)}" if filters else ""
        order_clause = f" ORDER BY {self._quote_identifier(fecha_column)} DESC" if fecha_column else ""
        sql = text(f"SELECT * FROM {table_name}{where_clause}{order_clause}{limit_clause} OFFSET :offset")

        rows = self.db.execute(sql, params).mappings().all()
        return [dict(row) for row in rows]

    def update_caja(self, caja_id: int, update_data: dict):
        db_obj = self.db.query(InformeAnalisisMensual).filter(InformeAnalisisMensual.id_movimiento == caja_id).first()
        if not db_obj: return None
        return self._update_and_map(db_obj, update_data)

    def update_fondo(self, fondo_id: int, update_data: dict):
        db_obj = self.db.query(InformeAnalisisMensual).filter(InformeAnalisisMensual.id_movimiento == fondo_id).first()
        if not db_obj: return None
        return self._update_and_map(db_obj, update_data)

    def update_banco(self, banco_id: int, update_data: dict):
        db_obj = self.db.query(InformeAnalisisMensual).filter(InformeAnalisisMensual.id_movimiento == banco_id).first()
        if not db_obj: return None
        return self._update_and_map(db_obj, update_data)
        
    def _update_and_map(self, db_obj: InformeAnalisisMensual, update_data: dict):
        # Mapear de vuelta los campos de la UI (debito -> cargo, etc.)
        if 'debito' in update_data: db_obj.cargo = update_data['debito']
        if 'credito' in update_data: db_obj.abono = update_data['credito']
        if 'tipo' in update_data: db_obj.tipo = update_data['tipo']
        
        # Saldo = deudor - acreedor roughly
        if 'deudor' in update_data or 'acreedor' in update_data:
            deudor = update_data.get('deudor', db_obj.saldo if db_obj.saldo and db_obj.saldo > 0 else 0)
            acreedor = update_data.get('acreedor', abs(db_obj.saldo) if db_obj.saldo and db_obj.saldo < 0 else 0)
            db_obj.saldo = deudor - acreedor

        self.db.commit()
        self.db.refresh(db_obj)
        return self._map_to_response(db_obj)

    # --- RAW IMPORT METHODS ---

    def get_or_create_empresa_raw(self, nombre: str, rut: str) -> EmpresaRaw:
        empresa = self.db.query(EmpresaRaw).filter(EmpresaRaw.rut == rut).first()
        if not empresa:
            empresa = EmpresaRaw(nombre=nombre, rut=rut)
            self.db.add(empresa)
            self.db.commit()
            self.db.refresh(empresa)
        return empresa

    def check_file_exists(self, filename: str) -> bool:
        """Verifica si un archivo ya fue importado buscando su nombre en la base de datos."""
        return self.db.query(InformeAnalisisMensual).filter(InformeAnalisisMensual.archivo_origen == filename).first() is not None

    def insert_movimientos_raw(self, movimientos: List[Dict]) -> int:
        """
        Inserta movimientos en la tabla unificada raw.informe_analisis_mensual.
        Filtra los registros duplicados validando fecha, numero, cuenta, cargo y abono.
        Retorna la cantidad de registros nuevos insertados.
        """
        if not movimientos:
            return 0

        def make_hash(empresa_id, fecha, numero, cuenta, cargo, abono):
            emp_str = str(empresa_id).strip()
            
            if not fecha:
                fecha_str = "none"
            elif hasattr(fecha, "strftime"):
                fecha_str = fecha.strftime("%Y-%m-%d")
            else:
                fecha_str = str(fecha).split()[0].strip()
                
            if numero is None or str(numero).lower() in ("none", "nan") or str(numero).strip() == "":
                num_str = "none"
            else:
                try:
                    num_str = str(int(float(str(numero).strip())))
                except:
                    num_str = str(numero).strip()
                    
            cuenta_str = str(cuenta).replace(" ", "").strip() if cuenta else "none"
            
            try:
                cargo_val = float(cargo) if cargo is not None else 0.0
            except:
                cargo_val = 0.0
            try:
                abono_val = float(abono) if abono is not None else 0.0
            except:
                abono_val = 0.0
                
            cargo_str = f"{cargo_val:.2f}"
            abono_str = f"{abono_val:.2f}"
            
            return f"{emp_str}_{fecha_str}_{num_str}_{cuenta_str}_{cargo_str}_{abono_str}"

        # Obtener rango de fechas para acotar la consulta a la BD
        fechas = [m.get('fecha') for m in movimientos if m.get('fecha')]
        min_fecha = min(fechas) if fechas else None
        max_fecha = max(fechas) if fechas else None

        existing_hashes = set()
        if min_fecha and max_fecha:
            existing_records = self.db.query(
                InformeAnalisisMensual.empresa_id,
                InformeAnalisisMensual.fecha,
                InformeAnalisisMensual.numero,
                InformeAnalisisMensual.cuenta,
                InformeAnalisisMensual.cargo,
                InformeAnalisisMensual.abono
            ).filter(
                InformeAnalisisMensual.fecha >= min_fecha,
                InformeAnalisisMensual.fecha <= max_fecha
            ).all()

            for rec in existing_records:
                h = make_hash(rec.empresa_id, rec.fecha, rec.numero, rec.cuenta, rec.cargo, rec.abono)
                existing_hashes.add(h)

        objects = []
        for m in movimientos:
            emp = self.get_or_create_empresa_raw(m['empresa_nombre'], m['empresa_rut'])
            
            # Generar hash del movimiento actual para comparar
            h = make_hash(emp.id, m.get('fecha'), m.get('numero'), m.get('cuenta'), m.get('cargo'), m.get('abono'))
            
            if h in existing_hashes:
                continue # Ya existe en la BD
                
            obj = InformeAnalisisMensual(
                empresa_id=emp.id,
                fecha_subida=m.get('fecha_informe'),
                periodo_inicio=m.get('periodo_inicio'),
                periodo_fin=m.get('periodo_fin'),
                mes=m.get('mes'),
                anio=m.get('anio'),
                archivo_origen=m.get('archivo_origen'),
                cuenta=m.get('cuenta'),
                descripcion=m.get('descripcion'),
                fecha=m.get('fecha'),
                tipo=m.get('tipo'),
                numero=m.get('numero'),
                id_ficha=m.get('id_ficha'),
                ficha=m.get('ficha'),
                cargo=m.get('cargo'),
                abono=m.get('abono'),
                saldo=m.get('saldo'),
                codigo_doc=m.get('codigo_doc'),
                documento=m.get('documento'),
                vencimiento=m.get('vencimiento'),
                numero_doc=m.get('numero_doc'),
                tipo_mov=m.get('tipo_mov'),
                serie=m.get('serie'),
                numero_mov=m.get('numero_mov'),
                moneda_ref=m.get('moneda_ref'),
                codigo_doc_pago=m.get('codigo_doc_pago'),
                doc_pago=m.get('doc_pago'),
                numero_doc_pago=m.get('numero_doc_pago'),
                serie_doc_pago=m.get('serie_doc_pago'),
                comentario=m.get('comentario')
            )
            objects.append(obj)
            # Agregar a hashes para evitar duplicados dentro del mismo archivo excel
            existing_hashes.add(h) 
        
        if objects:
            self.db.bulk_save_objects(objects)
            self.db.commit()
            
        return len(objects)

    def get_raw_cajas(self, fecha_inicio: date, fecha_fin: date) -> List[dict]:
        # DISTINCT ON (idcajaglobal) garantiza que cada caja aparezca una sola vez,
        # tomando el registro más reciente según cargado_en en caso de duplicados en raw.cajas.
        # El filtro y orden son por fechafin (fecha de cierre de caja).
        # Detectamos de manera dinámica si las columnas de auditoría tienen o no guion bajo.
        inspector = inspect(self.db.bind)
        columns = [c["name"] for c in inspector.get_columns("cajas", schema="raw")]
        
        cargado_column = "_cargado_en" if "_cargado_en" in columns else "cargado_en" if "cargado_en" in columns else None
        fecha_req_column = "_fecha_req" if "_fecha_req" in columns else "fecha_req" if "fecha_req" in columns else None
        
        cargado_select = f"{cargado_column} AS cargado_en" if cargado_column else "NULL::timestamp AS cargado_en"
        cargado_order = f", {cargado_column} DESC" if cargado_column else ""
        fecha_req_select = f"{fecha_req_column} AS fecha_req" if fecha_req_column else "NULL::date AS fecha_req"
        
        sql = f"""
            SELECT DISTINCT ON (idcajaglobal)
                idcajaglobal, idcaja, nombreagencia, rut, nombre,
                fechainicio, fechafin, efectivo, tarjeta, ingresos, egresos, total,
                n_deposito, deposito_banco_estado, deposito_usuario, tiene_recaudacion,
                {cargado_select}, {fecha_req_select}
            FROM raw.cajas
            WHERE fechafin::date >= :fecha_inicio
              AND fechafin::date <= :fecha_fin
            ORDER BY idcajaglobal {cargado_order}
        """
        rows = self.db.execute(text(sql), {
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin
        }).mappings().all()
        
        return [self._serialize_caja_row(dict(row)) for row in rows]

    def _serialize_caja_row(self, row: Dict[str, Any]) -> Dict[str, Any]:
        from decimal import Decimal
        return {
            key: (val.isoformat() if isinstance(val, (date, datetime))
                  else float(val) if isinstance(val, Decimal)
                  else val)
            for key, val in row.items()
        }
