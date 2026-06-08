from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.db.models import BoletoModel
from app.schemas.boleto import DetalleBoletoResponse 

router = APIRouter(prefix="/boletos", tags=["Boletos"])

@router.get("/", response_model=List[DetalleBoletoResponse])
def listar_boletos(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    # SQLAlchemy cargará automáticamente cliente, viaje, etc. por las 'relationships'
    return db.query(BoletoModel).offset(skip).limit(limit).all()

@router.get("/{numero_boleto}", response_model=DetalleBoletoResponse)
def obtener_boleto(numero_boleto: str, db: Session = Depends(get_db)):
    boleto = db.query(BoletoModel).filter(BoletoModel.numero_boleto == numero_boleto).first()
    if not boleto:
        raise HTTPException(status_code=404, detail="Boleto no encontrado")
    return boleto