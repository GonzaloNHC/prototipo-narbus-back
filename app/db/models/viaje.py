from sqlalchemy import Column, Integer, String, Date, Time
from sqlalchemy.orm import relationship
from app.db.session import Base

class ViajeModel(Base):
    __tablename__ = "viajes"

    id_viaje = Column(Integer, primary_key=True, index=True, autoincrement=True)
    origen = Column(String)
    destino = Column(String)
    ruta = Column(String)
    fecha_salida = Column(String)  # Cambiado de Date a String para aceptar '24/03/2026'
    hora_salida = Column(String)   # Cambiado de Time a String para aceptar '10:30'
    web_origen = Column(String, nullable=True)

    # Relación inversa: Un viaje puede tener muchos boletos asociados
    boletos = relationship("BoletoModel", back_populates="viaje")