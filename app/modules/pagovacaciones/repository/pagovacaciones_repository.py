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
            text("SELECT current_database() AS database_name, version() AS server_version")
        ).mappings().one()
        return {
            "status": "ok",
            "database": row["database_name"],
            "server_version": row["server_version"],
        }

    def list_tables(self) -> List[Dict[str, Any]]:
        query = text(
            """
            SELECT table_name, table_type, NULL as table_rows
            FROM information_schema.tables
            WHERE table_schema = 'igillai1_pagovacaciones'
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
                SELECT column_name, data_type as column_type, is_nullable, NULL as column_key,
                       column_default, NULL as extra
                FROM information_schema.columns
                WHERE table_schema = 'igillai1_pagovacaciones'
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
                where_parts.append(f'EXTRACT(YEAR FROM "{date_column}") = :anio')
                params["anio"] = anio
            if mes is not None:
                where_parts.append(f'EXTRACT(MONTH FROM "{date_column}") = :mes')
                params["mes"] = mes

        where_sql = f" WHERE {' AND '.join(where_parts)}" if where_parts else ""

        if order_by:
            is_desc = order_by.upper().endswith(" DESC")
            col_name = order_by[:-5].strip() if is_desc else order_by
            if col_name not in columns:
                raise ValueError(f"La columna '{col_name}' no existe en {table_name}")
            order_sql = f' ORDER BY "{col_name}" {"DESC" if is_desc else "ASC"}'
        elif "id" in columns:
            order_sql = ' ORDER BY "id"'
        else:
            order_sql = ""

        total = self.db.execute(
            text(f'SELECT COUNT(*) FROM "{table_name}"{where_sql}'),
            params,
        ).scalar_one()

        rows = self.db.execute(
            text(
                f"""
                SELECT *
                FROM "{table_name}"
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

    def create_vacation_payment(self, data: Dict[str, Any]) -> Dict[str, Any]:
        required = ["employee_id", "registration_date", "vacation_year", "payment_date", "days_paid", "payment_amount"]
        missing = [field for field in required if data.get(field) in (None, "")]
        if missing:
            raise ValueError(f"Campos requeridos faltantes: {', '.join(missing)}")

        result = self.db.execute(
            text(
                """
                INSERT INTO vacation_payments
                    (employee_id, registration_date, vacation_year, payment_date,
                     days_paid, payment_amount, details, created_by)
                VALUES
                    (:employee_id, :registration_date, :vacation_year, :payment_date,
                     :days_paid, :payment_amount, :details, :created_by)
                RETURNING id
                """
            ),
            {
                "employee_id": data["employee_id"],
                "registration_date": data["registration_date"],
                "vacation_year": data["vacation_year"],
                "payment_date": data["payment_date"],
                "days_paid": data["days_paid"],
                "payment_amount": data["payment_amount"],
                "details": data.get("details"),
                "created_by": data.get("created_by"),
            },
        )
        row_id = result.scalar()
        self.db.commit()
        row = self.db.execute(
            text("SELECT * FROM vacation_payments WHERE id = :id"),
            {"id": row_id},
        ).mappings().one()
        return self._serialize_row(dict(row))

    def update_vacation_payment(self, payment_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        required = ["employee_id", "registration_date", "vacation_year", "payment_date", "days_paid", "payment_amount"]
        missing = [field for field in required if data.get(field) in (None, "")]
        if missing:
            raise ValueError(f"Campos requeridos faltantes: {', '.join(missing)}")

        result = self.db.execute(
            text(
                """
                UPDATE vacation_payments
                SET employee_id = :employee_id,
                    registration_date = :registration_date,
                    vacation_year = :vacation_year,
                    payment_date = :payment_date,
                    days_paid = :days_paid,
                    payment_amount = :payment_amount,
                    details = :details,
                    created_by = :created_by
                WHERE id = :id
                """
            ),
            {
                "id": payment_id,
                "employee_id": data["employee_id"],
                "registration_date": data["registration_date"],
                "vacation_year": data["vacation_year"],
                "payment_date": data["payment_date"],
                "days_paid": data["days_paid"],
                "payment_amount": data["payment_amount"],
                "details": data.get("details"),
                "created_by": data.get("created_by"),
            },
        )
        if result.rowcount == 0:
            self.db.rollback()
            raise ValueError("Registro de vacaciones no encontrado")
        self.db.commit()
        row = self.db.execute(
            text("SELECT * FROM vacation_payments WHERE id = :id"),
            {"id": payment_id},
        ).mappings().one()
        return self._serialize_row(dict(row))

    def delete_vacation_payment(self, payment_id: int) -> Dict[str, Any]:
        result = self.db.execute(
            text("DELETE FROM vacation_payments WHERE id = :id"),
            {"id": payment_id},
        )
        if result.rowcount == 0:
            self.db.rollback()
            raise ValueError("Registro de vacaciones no encontrado")
        self.db.commit()
        return {"deleted": True, "id": payment_id}

    def import_employees(self, rows: List[Dict[str, Any]]) -> Dict[str, Any]:
        columns = {column["name"] for column in self.list_columns("employees")}
        required_columns = {"first_name", "last_name", "rut", "position", "hire_date"}
        missing_columns = required_columns - columns
        if missing_columns:
            raise ValueError(f"Columnas faltantes en employees: {', '.join(sorted(missing_columns))}")

        imported = 0
        updated = 0
        skipped: List[Dict[str, Any]] = []

        for index, source in enumerate(rows, start=2):
            normalized = self._normalize_employee_import_row(source)
            missing = [field for field in ("first_name", "last_name", "rut") if not normalized.get(field)]
            if missing:
                skipped.append({"row": index, "reason": f"Campos faltantes: {', '.join(missing)}"})
                continue

            existing_id = self.db.execute(
                text("SELECT id FROM employees WHERE rut = :rut LIMIT 1"),
                {"rut": normalized["rut"]},
            ).scalar()

            payload = {
                "first_name": normalized["first_name"],
                "last_name": normalized["last_name"],
                "rut": normalized["rut"],
                "position": normalized.get("position") or "",
                "hire_date": normalized.get("hire_date") or None,
            }

            if existing_id:
                self.db.execute(
                    text(
                        """
                        UPDATE employees
                        SET first_name = :first_name,
                            last_name = :last_name,
                            position = :position,
                            hire_date = :hire_date
                        WHERE id = :id
                        """
                    ),
                    {**payload, "id": existing_id},
                )
                updated += 1
            else:
                self.db.execute(
                    text(
                        """
                        INSERT INTO employees
                            (first_name, last_name, rut, position, hire_date, is_active)
                        VALUES
                            (:first_name, :last_name, :rut, :position, :hire_date, 1)
                        """
                    ),
                    payload,
                )
                imported += 1

        self.db.commit()
        return {
            "imported": imported,
            "updated": updated,
            "skipped": skipped,
            "total_received": len(rows),
        }

    def _normalize_employee_import_row(self, row: Dict[str, Any]) -> Dict[str, Any]:
        def pick(*names: str) -> Any:
            normalized_keys = {self._normalize_header(key): value for key, value in row.items()}
            for name in names:
                key = self._normalize_header(name)
                if normalized_keys.get(key) not in (None, ""):
                    return normalized_keys[key]
            return None

        return {
            "first_name": self._clean_text(pick("nombre", "first_name", "nombres")),
            "last_name": self._clean_text(pick("apellido", "last_name", "apellidos")),
            "rut": self._clean_text(pick("rut", "run")),
            "position": self._clean_text(pick("cargo", "position")),
            "hire_date": self._normalize_date(pick("fecha ingreso", "fecha_ingreso", "hire_date", "fecha contratacion")),
        }

    def _normalize_header(self, value: Any) -> str:
        text_value = str(value or "").strip().lower()
        replacements = {
            "á": "a",
            "é": "e",
            "í": "i",
            "ó": "o",
            "ú": "u",
            "ñ": "n",
        }
        for source, target in replacements.items():
            text_value = text_value.replace(source, target)
        return text_value.replace("_", " ")

    def _clean_text(self, value: Any) -> str:
        if value is None:
            return ""
        return str(value).strip()

    def _normalize_date(self, value: Any) -> Optional[str]:
        if value in (None, ""):
            return None
        if isinstance(value, datetime):
            return value.date().isoformat()
        if isinstance(value, date):
            return value.isoformat()
        text_value = str(value).strip()
        for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
            try:
                return datetime.strptime(text_value, fmt).date().isoformat()
            except ValueError:
                continue
        return text_value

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
