from sqlalchemy.orm import Session
from app.modules.custodia.service.custodia_service import CustodiaService
from datetime import date

class CustodiaController:
    def __init__(self, db: Session):
        self.service = CustodiaService(db)

    def get_encomiendas(self, skip: int = 0, limit: int = 100):
        return self.service.get_encomiendas(skip=skip, limit=limit)

    def get_encomiendas_by_date(self, start_date: date, end_date: date):
        return self.service.get_encomiendas_by_date(start_date, end_date)
