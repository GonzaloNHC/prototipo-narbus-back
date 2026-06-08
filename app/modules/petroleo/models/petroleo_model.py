from sqlalchemy import Column, Integer, String, Date, Float
from app.core.database import Base

class PetroleoModel(Base):
    """
    Representa la vista vw_consumo_diario de la base de datos Neon.
    Contiene información diaria de consumo de combustible y rendimiento por bus.
    """
    __tablename__ = "vw_consumo_diario"
    __table_args__ = {"schema": "public"}
    
    # SQLAlchemy requiere al menos una columna declarada como primary_key para mapear.
    # Dado que es una vista de consumo diario por bus, bus_id + fecha sirven como PK compuesta.
    bus_id = Column(Integer, primary_key=True)
    fecha = Column(Date, primary_key=True)
    
    n_bus = Column(String)
    patente = Column(String)
    litros_dia = Column(Float)
    km_dia = Column(Float)
    rendimiento_dia = Column(Float)
    gasto_total = Column(Float)
    empresa_ruta = Column(String)
    rutas_dia = Column(String)
    conductor1_nombre = Column(String)
    conductor2_nombre = Column(String)
    auxiliar1_nombre = Column(String)
