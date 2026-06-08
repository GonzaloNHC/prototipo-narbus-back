from sqlalchemy.orm import Session
from app.modules.custodia.models.custodia_model import CustodiaModel
from datetime import date
from typing import List, Optional

class CustodiaRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, skip: int = 0, limit: int = 100) -> List[dict]:
        from sqlalchemy import text
        sql = text("""
            SELECT 
                c.*,
                COALESCE(c.usuario_nombre, b.nombre) as usuario_nombre
            FROM public.custodia_cab c
            LEFT JOIN public.boleteros b ON c.usuario = b.id_boletero
            ORDER BY c.fecha DESC, c.hora DESC
            LIMIT :limit OFFSET :skip
        """)
        result = self.db.execute(sql, {"limit": limit, "skip": skip}).fetchall()
        return [dict(row._mapping) for row in result]

    def get_by_date_range(self, start_date: date, end_date: date) -> List[dict]:
        from sqlalchemy import text
        sql = text("""
            SELECT 
                c.*,
                COALESCE(c.usuario_nombre, b.nombre) as usuario_nombre
            FROM public.custodia_cab c
            LEFT JOIN public.boleteros b ON c.usuario = b.id_boletero
            WHERE c.fecha >= :start_date AND c.fecha <= :end_date
            ORDER BY c.fecha DESC, c.hora DESC
        """)
        result = self.db.execute(sql, {"start_date": start_date, "end_date": end_date}).fetchall()
        return [dict(row._mapping) for row in result]

    def get_by_id(self, id_custodia_cab: int) -> Optional[CustodiaModel]:
        return self.db.query(CustodiaModel).filter(CustodiaModel.id_custodia_cab == id_custodia_cab).first()
