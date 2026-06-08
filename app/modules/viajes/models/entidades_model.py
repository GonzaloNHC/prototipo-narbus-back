from sqlalchemy import Column, Integer, String, Date, BigInteger, ForeignKey
from app.core.database import Base

class BusesModel(Base):
    __tablename__ = "buses"
    __table_args__ = {"schema": "public"}
    
    id = Column(Integer, primary_key=True)
    patente = Column(String, unique=True, nullable=False)
    n_bus = Column(String)

class ConductoresModel(Base):
    __tablename__ = "conductores"
    __table_args__ = {"schema": "public"}
    
    id = Column(Integer, primary_key=True)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(30))
    rut = Column(String(20), nullable=False)

class ViajeMaestroModel(Base):
    __tablename__ = "viajes"
    __table_args__ = {"schema": "public"}
    
    id_viaje = Column(BigInteger, primary_key=True)
    id_bus = Column(Integer, ForeignKey("public.buses.id"))
    id_conductor1 = Column(Integer, ForeignKey("public.conductores.id"))
    id_conductor2 = Column(Integer, ForeignKey("public.conductores.id"), nullable=True)
    id_conductor3 = Column(Integer, ForeignKey("public.conductores.id"), nullable=True)
    fecha_salida = Column(Date)
    hora_salida = Column(String) # Lo tratamos como string por consistencia con el casting que venimos haciendo
