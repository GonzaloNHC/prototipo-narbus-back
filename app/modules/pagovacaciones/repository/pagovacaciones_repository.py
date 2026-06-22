from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional

from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session


class PagovacacionesRepository:
    ALLOWED_TABLES = {
        "audit_log",
        "employees",
        "vacation_payments",
    }

    DEFAULT_DATE_COLUMNS = {
        "audit_log": "created_at",
        "employees": "hire_date",
        "vacation_payments": "payment_date",
    }

    def __init__(self, db: Session):
        self.db = db

    def health(self) -> Dict[str, Optional[str]]:
        row = self.db.execute(
            text("SELECT DATABASE() AS database_name, VERSION() AS server_version")
        ).mappings().one()
        return {
            "status": "ok",
            "database": row["database_name"],
            "server_version": row["server_version"],
        }

    def list_tables(self) -> List[Dict[str, Any]]:
        query = text(
            """
            SELECT table_name, table_type, table_rows
            FROM information_schema.tables
            WHERE table_schema = DATABASE()
              AND table_name IN :table_names
            ORDER BY table_name
            """
        ).bindparams(bindparam("table_names", expanding=True))

        rows = self.db.execute(
            query,
            {"table_names": tuple(sorted(self.ALLOWED_TABLES))},
        ).mappings()

        return [
            {
                "name": row["table_name"],
                "type": row["table_type"],
                "rows_estimate": row["table_rows"],
            }
            for row in rows
        ]

    def list_columns(self, table_name: str) -> List[Dict[str, Any]]:
        self._ensure_allowed_table(table_name)
        rows = self.db.execute(
            text(
                """
                SELECT column_name, column_type, is_nullable, column_key,
                       column_default, extra
                FROM information_schema.columns
                WHERE table_schema = DATABASE()
                  AND table_name = :table_name
                ORDER BY ordinal_position
                """
            ),
            {"table_name": table_name},
        ).mappings()

        return [
            {
                "name": row["column_name"],
                "type": row["column_type"],
                "nullable": row["is_nullable"] == "YES",
                "key": row["column_key"] or None,
                "default": row["column_default"],
                "extra": row["extra"] or None,
            }
            for row in rows
        ]

    def get_rows(
        self,
        table_name: str,
        limit: int,
        offset: int,
        order_by: Optional[str] = None,
        anio: Optional[int] = None,
        mes: Optional[int] = None,
        date_column: Optional[str] = None,
    ) -> Dict[str, Any]:
        self._ensure_allowed_table(table_name)
        columns = {column["name"] for column in self.list_columns(table_name)}
        date_column = date_column or self.DEFAULT_DATE_COLUMNS.get(table_name)

        where_parts = []
        params = {"limit": limit, "offset": offset}

        if anio is not None or mes is not None:
            if date_column not in columns:
                raise ValueError(f"La columna de fecha '{date_column}' no existe en {table_name}")
            if anio is not None:
                where_parts.append(f"YEAR(`{date_column}`) = :anio")
                params["anio"] = anio
            if mes is not None:
                where_parts.append(f"MONTH(`{date_column}`) = :mes")
                params["mes"] = mes

        where_sql = f" WHERE {' AND '.join(where_parts)}" if where_parts else ""

        if order_by:
            if order_by not in columns:
                raise ValueError(f"La columna '{order_by}' no existe en {table_name}")
            order_sql = f" ORDER BY `{order_by}`"
        elif "id" in columns:
            order_sql = " ORDER BY `id`"
        else:
            order_sql = ""

        total = self.db.execute(
            text(f"SELECT COUNT(*) FROM `{table_name}`{where_sql}"),
            params,
        ).scalar_one()

        rows = self.db.execute(
            text(
                f"""
                SELECT *
                FROM `{table_name}`
                {where_sql}
                {order_sql}
                LIMIT :limit OFFSET :offset
                """
            ),
            params,
        ).mappings()

        return {
            "table": table_name,
            "limit": limit,
            "offset": offset,
            "total": total,
            "rows": [self._serialize_row(dict(row)) for row in rows],
        }

    def _ensure_allowed_table(self, table_name: str) -> None:
        if table_name not in self.ALLOWED_TABLES:
            allowed = ", ".join(sorted(self.ALLOWED_TABLES))
            raise ValueError(f"Tabla no permitida. Tablas disponibles: {allowed}")

    def _serialize_row(self, row: Dict[str, Any]) -> Dict[str, Any]:
        return {key: self._serialize_value(value) for key, value in row.items()}

    def _serialize_value(self, value: Any) -> Any:
        if isinstance(value, (date, datetime)):
            return value.isoformat()
        if isinstance(value, Decimal):
            return float(value)
        if isinstance(value, bytes):
            return value.decode("utf-8", errors="replace")
        return value
