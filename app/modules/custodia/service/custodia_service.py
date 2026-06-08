from sqlalchemy.orm import Session
from app.modules.custodia.repository.custodia_repository import CustodiaRepository
from datetime import date
from typing import List

class CustodiaService:
    def __init__(self, db: Session):
        self.repository = CustodiaRepository(db)

    def get_encomiendas(self, skip: int = 0, limit: int = 100):
        return self.repository.get_all(skip=skip, limit=limit)

    def get_encomiendas_by_date(self, start_date: date, end_date: date):
        return self.repository.get_by_date_range(start_date, end_date)
