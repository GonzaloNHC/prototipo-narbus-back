from sqlalchemy import Column, Integer, String, DateTime, Numeric, BigInteger, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class CargaDetalladaViajesModel(Base):
    """
    Representa la vista vw_carga_detallada_viajes de la base de datos Neon.
    Enlaza cada carga con sus viajes realizados en el periodo.
    """
    __tablename__ = "mvw_carga_detallada_viajes"
    __table_args__ = {"schema": "public"}
    
    id_carga = Column(BigInteger, ForeignKey("public.mvw_carga_detallada.id_carga"), primary_key=True)
    bus_id = Column(Integer)
    fecha_hora_carga = Column(DateTime)
    fecha_hora_siguiente_carga = Column(DateTime)
    id_viaje = Column(BigInteger, primary_key=True)
    fecha_hora_salida = Column(DateTime)
    ruta = Column(String)
    empresa_ruta = Column(String)
    clasificacion = Column(String)
    distancia_ruta = Column(Numeric)
    conductor1 = Column(String)
    conductor2 = Column(String)
    auxiliar1 = Column(String)

    # Relación inversa (usamos string para evitar problemas de importación circular)
    carga = relationship("CargaDetalladaModel", back_populates="viajes", lazy="select")

    def __repr__(self):
        return f"<CargaDetalladaViaje(carga={self.id_carga}, viaje={self.id_viaje}, ruta='{self.ruta}')>"
