from datetime import date, datetime, time, timedelta
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy import text
from sqlalchemy.orm import Session

class TransportesRepository:
    def __init__(self, db: Session):
        self.db = db

    def _serialize_row(self, row: Dict[str, Any]) -> Dict[str, Any]:
        return {key: self._serialize_value(value) for key, value in row.items()}

    def _serialize_value(self, value: Any) -> Any:
        if isinstance(value, (date, datetime)):
            return value.isoformat()
        if isinstance(value, time):
            return value.strftime("%H:%M:%S")
        if isinstance(value, timedelta):
            total_seconds = int(value.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        if isinstance(value, Decimal):
            return float(value)
        if isinstance(value, bytes):
            return value.decode("utf-8", errors="replace")
        return value

    # ==========================================
    #   INSTITUCIONES CRUD
    # ==========================================
    def get_instituciones(self, search: Optional[str] = None) -> List[Dict[str, Any]]:
        query_str = "SELECT * FROM instituciones"
        params = {}
        if search:
            query_str += " WHERE nombre LIKE :search OR rut LIKE :search"
            params["search"] = f"%{search}%"
        query_str += " ORDER BY nombre ASC"
        
        rows = self.db.execute(text(query_str), params).mappings().all()
        return [self._serialize_row(dict(row)) for row in rows]

    def get_institucion_by_id(self, inst_id: int) -> Optional[Dict[str, Any]]:
        row = self.db.execute(
            text("SELECT * FROM instituciones WHERE id = :id"),
            {"id": inst_id}
        ).mappings().first()
        return self._serialize_row(dict(row)) if row else None

    def create_institucion(self, data: Dict[str, Any]) -> Dict[str, Any]:
        result = self.db.execute(
            text("""
                INSERT INTO instituciones (nombre, rut, telefono)
                VALUES (:nombre, :rut, :telefono)
                RETURNING id
            """),
            {
                "nombre": data.get("nombre"),
                "rut": data.get("rut"),
                "telefono": data.get("telefono")
            }
        )
        new_id = result.scalar()
        self.db.commit()
        return self.get_institucion_by_id(new_id)

    def update_institucion(self, inst_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        self.db.execute(
            text("""
                UPDATE instituciones
                SET nombre = COALESCE(:nombre, nombre),
                    rut = COALESCE(:rut, rut),
                    telefono = COALESCE(:telefono, telefono)
                WHERE id = :id
            """),
            {
                "id": inst_id,
                "nombre": data.get("nombre"),
                "rut": data.get("rut"),
                "telefono": data.get("telefono")
            }
        )
        self.db.commit()
        return self.get_institucion_by_id(inst_id)

    def delete_institucion(self, inst_id: int) -> bool:
        result = self.db.execute(
            text("DELETE FROM instituciones WHERE id = :id"),
            {"id": inst_id}
        )
        self.db.commit()
        return result.rowcount > 0

    # ==========================================
    #   VIAJES CRUD
    # ==========================================
    def get_viajes(
        self, search: Optional[str] = None, limit: int = 100, offset: int = 0
    ) -> Tuple[List[Dict[str, Any]], int]:
        where_parts = []
        params = {"limit": limit, "offset": offset}
        
        if search:
            where_parts.append("(institucion LIKE :search OR servicio LIKE :search OR detalles LIKE :search OR CAST(numero AS CHAR) LIKE :search)")
            params["search"] = f"%{search}%"
            
        where_sql = f" WHERE {' AND '.join(where_parts)}" if where_parts else ""
        
        total = self.db.execute(
            text(f"SELECT COUNT(*) FROM viajes {where_sql}"),
            params
        ).scalar_one()
        
        query_str = f"""
            SELECT * FROM viajes
            {where_sql}
            ORDER BY fecha_salida DESC, id DESC
            LIMIT :limit OFFSET :offset
        """
        rows = self.db.execute(text(query_str), params).mappings().all()
        return [self._serialize_row(dict(row)) for row in rows], total

    def get_viaje_by_id(self, viaje_id: int) -> Optional[Dict[str, Any]]:
        row = self.db.execute(
            text("SELECT * FROM viajes WHERE id = :id"),
            {"id": viaje_id}
        ).mappings().first()
        return self._serialize_row(dict(row)) if row else None

    def create_viaje(self, data: Dict[str, Any]) -> Dict[str, Any]:
        result = self.db.execute(
            text("""
                INSERT INTO viajes (
                    numero, valor, institucion, servicio, fecha_salida, hora_salida,
                    fecha_regreso, hora_regreso, detalles, estado_pago, factura,
                    sin_factura, fecha_pago, forma_pago, monto_pagado
                ) VALUES (
                    :numero, :valor, :institucion, :servicio, :fecha_salida, :hora_salida,
                    :fecha_regreso, :hora_regreso, :detalles, :estado_pago, :factura,
                    :sin_factura, :fecha_pago, :forma_pago, :monto_pagado
                )
                RETURNING id
            """),
            {
                "numero": data.get("numero"),
                "valor": data.get("valor", 0),
                "institucion": data.get("institucion"),
                "servicio": data.get("servicio"),
                "fecha_salida": data.get("fecha_salida"),
                "hora_salida": data.get("hora_salida"),
                "fecha_regreso": data.get("fecha_regreso"),
                "hora_regreso": data.get("hora_regreso"),
                "detalles": data.get("detalles"),
                "estado_pago": data.get("estado_pago", "pendiente"),
                "factura": data.get("factura"),
                "sin_factura": 1 if data.get("sin_factura") else 0,
                "fecha_pago": data.get("fecha_pago"),
                "forma_pago": data.get("forma_pago"),
                "monto_pagado": data.get("monto_pagado", 0)
            }
        )
        new_id = result.scalar()
        self.db.commit()
        self.recalculate_viaje_pagos(new_id)
        return self.get_viaje_by_id(new_id)

    def update_viaje(self, viaje_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        update_fields = []
        params = {"id": viaje_id}
        
        for field in [
            "numero", "valor", "institucion", "servicio", "fecha_salida", "hora_salida",
            "fecha_regreso", "hora_regreso", "detalles", "factura", "fecha_pago", "forma_pago"
        ]:
            if field in data and data[field] is not None:
                update_fields.append(f"{field} = :{field}")
                params[field] = data[field]
                
        if "sin_factura" in data and data["sin_factura"] is not None:
            update_fields.append("sin_factura = :sin_factura")
            params["sin_factura"] = 1 if data["sin_factura"] else 0

        if update_fields:
            query = f"UPDATE viajes SET {', '.join(update_fields)} WHERE id = :id"
            self.db.execute(text(query), params)
            self.db.commit()
            
        self.recalculate_viaje_pagos(viaje_id)
        return self.get_viaje_by_id(viaje_id)

    def delete_viaje(self, viaje_id: int) -> bool:
        # Delete related payments first to preserve referential integrity if any foreign keys exist
        self.db.execute(text("DELETE FROM historial_pagos WHERE viaje_id = :viaje_id"), {"viaje_id": viaje_id})
        result = self.db.execute(
            text("DELETE FROM viajes WHERE id = :id"),
            {"id": viaje_id}
        )
        self.db.commit()
        return result.rowcount > 0

    # ==========================================
    #   COTIZACIONES CRUD
    # ==========================================
    def get_cotizaciones(self, search: Optional[str] = None) -> List[Dict[str, Any]]:
        query_str = "SELECT * FROM cotizaciones"
        params = {}
        if search:
            query_str += " WHERE cliente_nombre LIKE :search OR cliente_rut LIKE :search OR numero LIKE :search"
            params["search"] = f"%{search}%"
        query_str += " ORDER BY created_at DESC"
        
        rows = self.db.execute(text(query_str), params).mappings().all()
        return [self._serialize_row(dict(row)) for row in rows]

    def get_cotizacion_by_id(self, cotizacion_id: int) -> Optional[Dict[str, Any]]:
        row = self.db.execute(
            text("SELECT * FROM cotizaciones WHERE id = :id"),
            {"id": cotizacion_id}
        ).mappings().first()
        return self._serialize_row(dict(row)) if row else None

    def create_cotizacion(self, data: Dict[str, Any], user_id: Optional[int] = None) -> Dict[str, Any]:
        result = self.db.execute(
            text("""
                INSERT INTO cotizaciones (
                    numero, cliente_nombre, cliente_rut, cliente_direccion, cliente_correo,
                    detalle, cantidad, fecha_salida, fecha_regreso, valor_unitario, valor_total, created_by
                ) VALUES (
                    :numero, :cliente_nombre, :cliente_rut, :cliente_direccion, :cliente_correo,
                    :detalle, :cantidad, :fecha_salida, :fecha_regreso, :valor_unitario, :valor_total, :created_by
                )
                RETURNING id
            """),
            {
                "numero": data.get("numero"),
                "cliente_nombre": data.get("cliente_nombre"),
                "cliente_rut": data.get("cliente_rut"),
                "cliente_direccion": data.get("cliente_direccion"),
                "cliente_correo": data.get("cliente_correo"),
                "detalle": data.get("detalle"),
                "cantidad": data.get("cantidad", 1),
                "fecha_salida": data.get("fecha_salida"),
                "fecha_regreso": data.get("fecha_regreso"),
                "valor_unitario": data.get("valor_unitario"),
                "valor_total": data.get("valor_total"),
                "created_by": user_id
            }
        )
        new_id = result.scalar()
        self.db.commit()
        return self.get_cotizacion_by_id(new_id)

    def update_cotizacion(self, cotizacion_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        update_fields = []
        params = {"id": cotizacion_id}
        
        for field in [
            "numero", "cliente_nombre", "cliente_rut", "cliente_direccion", "cliente_correo",
            "detalle", "cantidad", "fecha_salida", "fecha_regreso", "valor_unitario", "valor_total"
        ]:
            if field in data and data[field] is not None:
                update_fields.append(f"{field} = :{field}")
                params[field] = data[field]

        if update_fields:
            query = f"UPDATE cotizaciones SET {', '.join(update_fields)} WHERE id = :id"
            self.db.execute(text(query), params)
            self.db.commit()
            
        return self.get_cotizacion_by_id(cotizacion_id)

    def delete_cotizacion(self, cotizacion_id: int) -> bool:
        result = self.db.execute(
            text("DELETE FROM cotizaciones WHERE id = :id"),
            {"id": cotizacion_id}
        )
        self.db.commit()
        return result.rowcount > 0

    # ==========================================
    #   FACTURACION Y PAGOS
    # ==========================================
    def get_facturacion(self, estado: Optional[str] = None) -> List[Dict[str, Any]]:
        query_str = "SELECT id, numero, institucion, factura, sin_factura, valor, monto_pagado, estado_pago, fecha_salida FROM viajes"
        params = {}
        if estado:
            query_str += " WHERE estado_pago = :estado"
            params["estado"] = estado
        query_str += " ORDER BY fecha_salida DESC"
        
        rows = self.db.execute(text(query_str), params).mappings().all()
        result = []
        for r in rows:
            row_dict = dict(r)
            row_dict["saldo"] = row_dict["valor"] - row_dict["monto_pagado"]
            result.append(self._serialize_row(row_dict))
        return result

    def get_pagos_by_viaje(self, viaje_id: int) -> List[Dict[str, Any]]:
        rows = self.db.execute(
            text("SELECT * FROM historial_pagos WHERE viaje_id = :viaje_id ORDER BY fecha DESC, id DESC"),
            {"viaje_id": viaje_id}
        ).mappings().all()
        return [self._serialize_row(dict(row)) for row in rows]

    def add_pago(
        self, viaje_id: int, monto: int, fecha: date, forma_pago: Optional[str],
        comprobante: Optional[str], user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        result = self.db.execute(
            text("""
                INSERT INTO historial_pagos (viaje_id, monto, fecha, forma_pago, usuario_id, comprobante)
                VALUES (:viaje_id, :monto, :fecha, :forma_pago, :usuario_id, :comprobante)
                RETURNING id
            """),
            {
                "viaje_id": viaje_id,
                "monto": monto,
                "fecha": fecha,
                "forma_pago": forma_pago,
                "usuario_id": user_id,
                "comprobante": comprobante
            }
        )
        new_id = result.scalar()
        self.db.commit()
        self.recalculate_viaje_pagos(viaje_id)
        
        # Return new payment
        row = self.db.execute(
            text("SELECT * FROM historial_pagos WHERE id = :id"),
            {"id": new_id}
        ).mappings().first()
        return self._serialize_row(dict(row))

    def delete_pago(self, pago_id: int) -> bool:
        # Get viaje_id first
        viaje_id = self.db.execute(
            text("SELECT viaje_id FROM historial_pagos WHERE id = :id"),
            {"id": pago_id}
        ).scalar()
        
        if not viaje_id:
            return False
            
        result = self.db.execute(
            text("DELETE FROM historial_pagos WHERE id = :id"),
            {"id": pago_id}
        )
        self.db.commit()
        
        self.recalculate_viaje_pagos(viaje_id)
        return result.rowcount > 0

    def update_factura(self, viaje_id: int, factura: Optional[str], sin_factura: bool) -> Optional[Dict[str, Any]]:
        self.db.execute(
            text("""
                UPDATE viajes
                SET factura = :factura,
                    sin_factura = :sin_factura
                WHERE id = :id
            """),
            {
                "id": viaje_id,
                "factura": factura if factura else None,
                "sin_factura": 1 if sin_factura else 0
            }
        )
        self.db.commit()
        return self.get_viaje_by_id(viaje_id)

    def recalculate_viaje_pagos(self, viaje_id: int) -> None:
        # Sum all pagos for this viaje
        monto_total_pagado = self.db.execute(
            text("SELECT COALESCE(SUM(monto), 0) FROM historial_pagos WHERE viaje_id = :viaje_id"),
            {"viaje_id": viaje_id}
        ).scalar_one()
        
        # Get the value (valor) of the viaje
        valor_viaje = self.db.execute(
            text("SELECT valor FROM viajes WHERE id = :viaje_id"),
            {"viaje_id": viaje_id}
        ).scalar_one()
        
        estado_pago = "pagado" if monto_total_pagado >= valor_viaje else "pendiente"
        
        # Get last payment details if any
        last_pago = self.db.execute(
            text("SELECT fecha, forma_pago FROM historial_pagos WHERE viaje_id = :viaje_id ORDER BY fecha DESC, id DESC LIMIT 1"),
            {"viaje_id": viaje_id}
        ).mappings().first()
        
        fecha_pago = last_pago["fecha"] if last_pago else None
        forma_pago = last_pago["forma_pago"] if last_pago else None
        
        self.db.execute(
            text("""
                UPDATE viajes
                SET monto_pagado = :monto_pagado,
                    estado_pago = :estado_pago,
                    fecha_pago = :fecha_pago,
                    forma_pago = :forma_pago
                WHERE id = :viaje_id
            """),
            {
                "monto_pagado": monto_total_pagado,
                "estado_pago": estado_pago,
                "fecha_pago": fecha_pago,
                "forma_pago": forma_pago,
                "viaje_id": viaje_id
            }
        )
        self.db.commit()

    # ==========================================
    #   DASHBOARD STATS
    # ==========================================
    def get_dashboard_stats(self) -> Dict[str, int]:
        row = self.db.execute(
            text("""
                SELECT 
                    COALESCE(SUM(valor), 0) AS total_ventas,
                    COALESCE(SUM(monto_pagado), 0) AS total_recaudado,
                    COUNT(id) AS total_viajes
                FROM viajes
            """)
        ).mappings().one()
        
        total_ventas = int(row["total_ventas"])
        total_recaudado = int(row["total_recaudado"])
        saldo_pendiente = total_ventas - total_recaudado
        
        return {
            "total_ventas": total_ventas,
            "total_recaudado": total_recaudado,
            "saldo_pendiente": saldo_pendiente,
            "total_viajes": int(row["total_viajes"])
        }

    def get_dashboard_rows(self, search: Optional[str] = None, cliente: Optional[str] = None) -> List[Dict[str, Any]]:
        where_parts = []
        params = {}
        
        if search:
            where_parts.append("(institucion LIKE :search OR servicio LIKE :search OR CAST(numero AS CHAR) LIKE :search)")
            params["search"] = f"%{search}%"
        if cliente:
            where_parts.append("institucion = :cliente")
            params["cliente"] = cliente
            
        where_sql = f" WHERE {' AND '.join(where_parts)}" if where_parts else ""
        
        query_str = f"""
            SELECT id, numero, fecha_salida, institucion, servicio, valor, monto_pagado, estado_pago, factura, sin_factura
            FROM viajes
            {where_sql}
            ORDER BY fecha_salida DESC, id DESC
        """
        rows = self.db.execute(text(query_str), params).mappings().all()
        
        result = []
        for r in rows:
            row_dict = dict(r)
            row_dict["saldo"] = row_dict["valor"] - row_dict["monto_pagado"]
            row_dict["sin_factura"] = bool(row_dict["sin_factura"])
            result.append(self._serialize_row(row_dict))
            
        return result

    # ==========================================
    #   REPORTES FINANCIEROS
    # ==========================================
    def get_reporte(
        self, fecha_inicio: Optional[date] = None, fecha_fin: Optional[date] = None, cliente: Optional[str] = None
    ) -> Dict[str, Any]:
        where_parts = []
        params = {}
        
        if fecha_inicio:
            where_parts.append("fecha_salida >= :fecha_inicio")
            params["fecha_inicio"] = fecha_inicio
        if fecha_fin:
            where_parts.append("fecha_salida <= :fecha_fin")
            params["fecha_fin"] = fecha_fin
        if cliente:
            where_parts.append("institucion = :cliente")
            params["cliente"] = cliente
            
        where_sql = f" WHERE {' AND '.join(where_parts)}" if where_parts else ""
        
        query_stats = f"""
            SELECT 
                COUNT(id) AS total_viajes,
                COALESCE(SUM(monto_pagado), 0) AS total_recaudado,
                COALESCE(SUM(valor), 0) AS total_ventas,
                COALESCE(SUM(CASE WHEN (factura IS NOT NULL OR sin_factura = 1) THEN valor ELSE 0 END), 0) AS total_liberado
            FROM viajes
            {where_sql}
        """
        stats_row = self.db.execute(text(query_stats), params).mappings().one()
        
        total_viajes = int(stats_row["total_viajes"])
        total_recaudado = int(stats_row["total_recaudado"])
        total_ventas = int(stats_row["total_ventas"])
        total_liberado = int(stats_row["total_liberado"])
        saldo_pendiente = total_ventas - total_recaudado
        
        query_rows = f"""
            SELECT * FROM viajes
            {where_sql}
            ORDER BY fecha_salida ASC, id ASC
        """
        rows = self.db.execute(text(query_rows), params).mappings().all()
        
        result_rows = []
        for r in rows:
            row_dict = dict(r)
            row_dict["saldo"] = row_dict["valor"] - row_dict["monto_pagado"]
            result_rows.append(self._serialize_row(row_dict))
            
        return {
            "total_viajes": total_viajes,
            "total_recaudado": total_recaudado,
            "total_liberado": total_liberado,
            "saldo_pendiente": saldo_pendiente,
            "viajes": result_rows
        }
