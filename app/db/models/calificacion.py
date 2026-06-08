from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from app.db.session import Base

class CalificacionModel(Base):
    __tablename__ = "calificaciones"

    id_calificacion = Column(Integer, primary_key=True, index=True, autoincrement=True)
    puntualidad = Column(Integer)
    servicio = Column(Integer)
    calidad = Column(Integer)
    limpieza = Column(Integer)
    total_puntuacion = Column(Float)
    opinion = Column(String, nullable=True)

    # Relación con Boletos
    boletos = relationship("BoletoModel", back_populates="calificacion")