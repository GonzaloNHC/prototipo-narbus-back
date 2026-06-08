from sqlalchemy.orm import Session
from app.modules.banos.models.bano_model import BanoModel
from datetime import date
from typing import List, Optional

class BanoRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, skip: int = 0, limit: int = 100) -> List[BanoModel]:
        return self.db.query(BanoModel).offset(skip).limit(limit).all()

    def get_by_date_range(self, start_date: date, end_date: date) -> List[BanoModel]:
        return self.db.query(BanoModel).filter(
            BanoModel.fecha >= start_date,
            BanoModel.fecha <= end_date
        ).all()

    def get_by_id(self, id_baño: int) -> Optional[BanoModel]:
        return self.db.query(BanoModel).filter(BanoModel.id_baño == id_baño).first()
