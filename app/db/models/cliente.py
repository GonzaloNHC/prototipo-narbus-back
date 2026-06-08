from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.db.session import Base

class ClienteModel(Base):
    __tablename__ = "clientes"

    id_cliente = Column(Integer, primary_key=True, index=True)
    nombre_completo = Column(String)
    telefono = Column(String)

    boletos = relationship("BoletoModel", back_populates="cliente")