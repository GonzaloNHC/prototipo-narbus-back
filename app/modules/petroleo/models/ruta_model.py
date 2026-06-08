from sqlalchemy import Column, Integer, BigInteger, Text, String, Numeric
from app.core.database import Base

class RutaModel(Base):
    __tablename__ = "rutas"

    id = Column(BigInteger, primary_key=True, index=True)
    nombre = Column(Text, nullable=False)
    origen = Column(String(100), nullable=False)
    destino = Column(String(100), nullable=False)
    clasificacion = Column(String, nullable=True)
    tipo_ruta = Column(String, nullable=True)
    cant_asientos = Column(Integer, nullable=True)
    tramos = Column(Integer, nullable=True)
    distancia = Column(Numeric, nullable=True)
    empresa = Column(String, nullable=True)
    trayecto = Column(String(50), nullable=True)
    nombre_real = Column(Text, nullable=True)

    def __repr__(self):
        return f"<Ruta(id={self.id}, nombre='{self.nombre}', trayecto='{self.trayecto}')>"
