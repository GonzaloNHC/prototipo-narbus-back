# Model updated to fix stale column issue
from sqlalchemy import Column, Integer, String, DateTime, Numeric, BigInteger, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class CargaDetalladaModel(Base):
    """
    Representa la vista vw_carga_detallada de la base de datos Neon.
    Contiene información detallada de cada carga de combustible.
    """
    __tablename__ = "mvw_carga_detallada"
    __table_args__ = {"schema": "public"}
    
    id_carga = Column(BigInteger, primary_key=True)
    bus_id = Column(Integer)
    n_bus = Column(String)
    patente = Column(String)
    fecha_hora_carga = Column(DateTime)
    
    litros_cargados = Column(Numeric)
    km_recorridos = Column(Numeric)
    odometro = Column(Numeric)
    total_precio = Column(Numeric)
    
    rutas_realizadas = Column(String)
    total_viajes_periodo = Column(Integer)
    
    # Nuevos campos disponibles en la vista
    es_estanque_lleno = Column(String)
    region_donde_cargo = Column(String)
    empresas_involucradas = Column(String)
    clasificaciones_rutas = Column(String)

    # Relación con los viajes detallados
    viajes = relationship("CargaDetalladaViajesModel", back_populates="carga", primaryjoin="CargaDetalladaModel.id_carga == CargaDetalladaViajesModel.id_carga", foreign_keys="CargaDetalladaViajesModel.id_carga")

    def __repr__(self):
        return f"<CargaDetallada(id={self.id_carga}, n_bus='{self.n_bus}', fecha='{self.fecha_hora_carga}')>"
