from typing import Any, Dict, Optional

from sqlalchemy import text
from sqlalchemy.orm import Session


class EncomiendaRepository:
    SCHEMA = "public"
    TABLE = "encomiendas"

    ORDER_CANDIDATES = (
        "fecha",
        "fecha_envio",
        "fecha_ingreso",
        "fecha_creacion",
        "created_at",
        "cargado_en",
        "id_encomienda",
        "id",
    )
    DATE_CANDIDATES = (
        "fecha",
        "fecha_envio",
        "fecha_ingreso",
        "fecha_recepcion",
        "fecha_entrega",
        "fecha_registro",
        "fecha_emision",
        "fecha_documento",
        "fecha_pago",
        "fecha_creacion",
        "created_at",
        "updated_at",
        "cargado_en",
    )
    SEARCH_CANDIDATES = (
        "nro_encomienda",
        "numero_encomienda",
        "codigo",
        "folio",
        "tracking",
        "origen",
        "destino",
        "remitente",
        "destinatario",
        "estado",
        "tipo",
    )
    BADGE_CANDIDATES = (
        "estado",
        "estado_encomienda",
        "tipo",
        "tipo_encomienda",
        "prioridad",
        "servicio",
    )

    def __init__(self, db: Session):
        self.db = db

    def list(
        self,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
    ) -> Dict[str, Any]:
        columns = self._get_columns()
        if not columns:
            return {"total": 0, "skip": skip, "limit": limit, "items": []}

        where_clauses = []
        params: Dict[str, Any] = {"skip": skip, "limit": limit}

        search_columns = [column for column in self.SEARCH_CANDIDATES if column in columns]
        if search and search_columns:
            params["search"] = f"%{search.strip()}%"
            search_clauses = [
                f'CAST("{column}" AS TEXT) ILIKE :search'
                for column in search_columns
            ]
            where_clauses.append(f"({' OR '.join(search_clauses)})")

        date_column = self._pick_date_column(columns)
        if date_column and fecha_inicio:
            params["fecha_inicio"] = fecha_inicio
            where_clauses.append(f'DATE("{date_column}") >= :fecha_inicio')
        if date_column and fecha_fin:
            params["fecha_fin"] = fecha_fin
            where_clauses.append(f'DATE("{date_column}") <= :fecha_fin')

        where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
        order_sql = self._build_order_clause(columns)
        count_sql = text(f'SELECT COUNT(*) FROM "{self.SCHEMA}"."{self.TABLE}" {where_sql}')
        data_sql = text(f'''
            SELECT *
            FROM "{self.SCHEMA}"."{self.TABLE}"
            {where_sql}
            {order_sql}
            LIMIT :limit OFFSET :skip
        ''')

        total = self.db.execute(count_sql, params).scalar() or 0
        rows = self.db.execute(data_sql, params).fetchall()
        items = [self._with_distintivo(dict(row._mapping)) for row in rows]

        return {"total": total, "skip": skip, "limit": limit, "items": items}

    def _get_columns(self) -> set[str]:
        sql = text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_schema = :schema AND table_name = :table
        """)
        rows = self.db.execute(sql, {"schema": self.SCHEMA, "table": self.TABLE}).fetchall()
        return {row.column_name for row in rows}

    def _build_order_clause(self, columns: set[str]) -> str:
        for column in self.ORDER_CANDIDATES:
            if column in columns:
                return f'ORDER BY "{column}" DESC NULLS LAST'
        return ""

    def _pick_date_column(self, columns: set[str]) -> Optional[str]:
        for column in self.DATE_CANDIDATES:
            if column in columns:
                return column
        return None

    def _with_distintivo(self, item: Dict[str, Any]) -> Dict[str, Any]:
        label = self._pick_badge_label(item)
        item["distintivo"] = {
            "texto": label,
            "color": self._badge_color(label),
        }
        return item

    def _pick_badge_label(self, item: Dict[str, Any]) -> str:
        for column in self.BADGE_CANDIDATES:
            value = item.get(column)
            if value not in (None, ""):
                return str(value).strip()
        return "Encomienda"

    def _badge_color(self, label: str) -> str:
        value = label.lower()
        if any(word in value for word in ("entregado", "complet", "pagado", "ok")):
            return "green"
        if any(word in value for word in ("pendiente", "proceso", "transito")):
            return "amber"
        if any(word in value for word in ("anulado", "rechaz", "vencido", "problema")):
            return "red"
        if any(word in value for word in ("prioridad", "urgente", "express")):
            return "blue"
        return "gray"
