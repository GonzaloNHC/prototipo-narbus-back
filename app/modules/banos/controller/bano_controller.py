from sqlalchemy.orm import Session
from app.modules.banos.repository.bano_repository import BanoRepository
from app.modules.banos.schemas.bano_schema import BanoResponse
from datetime import date
from typing import List

class BanoController:
    def __init__(self, db: Session):
        self.repository = BanoRepository(db)

    def get_banos(self, skip: int = 0, limit: int = 100) -> List[BanoResponse]:
        banos = self.repository.get_all(skip=skip, limit=limit)
        return [BanoResponse.model_validate(b) for b in banos]

    def get_banos_by_date(self, start_date: date, end_date: date) -> List[BanoResponse]:
        banos = self.repository.get_by_date_range(start_date, end_date)
        return [BanoResponse.model_validate(b) for b in banos]
