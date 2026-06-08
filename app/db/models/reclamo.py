from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.db.session import Base

class ReclamoModel(Base):
    __tablename__ = "reclamos"

    id_reclamo = Column(Integer, primary_key=True, index=True, autoincrement=True)
    observaciones = Column(String, nullable=True)
    contactado = Column(Boolean, default=False)

    # Relación inversa: Un reclamo está asociado a un boleto
    # (O a muchos, si un reclamo abarca varios pasajes, pero según tu ETL es 1:1)
    boletos = relationship("BoletoModel", back_populates="reclamo")