from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.db.session import Base

class TripulacionModel(Base):
    __tablename__ = "tripulacion"

    id_tripulacion = Column(Integer, primary_key=True, index=True, autoincrement=True)
    conductor1 = Column(String)
    conductor2 = Column(String, nullable=True) # Algunos viajes cortos podrían no tener 2do conductor
    auxiliar = Column(String, nullable=True)
    bus = Column(String)

    # Relación inversa: Una tripulación aparece en muchos boletos
    boletos = relationship("BoletoModel", back_populates="tripulacion")