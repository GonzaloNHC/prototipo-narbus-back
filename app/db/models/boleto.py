from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base

class BoletoModel(Base):
    __tablename__ = "boletos"

    numero_boleto = Column(String, primary_key=True, index=True)
    id_cliente = Column(Integer, ForeignKey("clientes.id_cliente"))
    id_viaje = Column(Integer, ForeignKey("viajes.id_viaje"))
    id_tripulacion = Column(Integer, ForeignKey("tripulacion.id_tripulacion"))
    id_calificacion = Column(Integer, ForeignKey("calificaciones.id_calificacion"))
    id_reclamo = Column(Integer, ForeignKey("reclamos.id_reclamo"))

    # Relaciones
    cliente = relationship("ClienteModel", back_populates="boletos")
    viaje = relationship("ViajeModel", back_populates="boletos")
    tripulacion = relationship("TripulacionModel", back_populates="boletos")
    calificacion = relationship("CalificacionModel", back_populates="boletos")
    reclamo = relationship("ReclamoModel", back_populates="boletos")