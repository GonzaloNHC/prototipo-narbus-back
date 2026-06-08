from sqlalchemy import Column, Integer, String, Date, Float, BigInteger, TIMESTAMP, Numeric, Text, Time
from app.core.database import Base

class CustodiaModel(Base):
    """
    Representa la tabla custodia_cab de la base de datos Narbus.
    Esta tabla contiene el resumen de las ventas de servicios de custodia.
    """
    __tablename__ = "custodia_cab"
    __table_args__ = {"schema": "public"}

    id_custodia_cab = Column(Integer, primary_key=True, index=True)
    usuario = Column(Integer)
    agencia = Column(Text)
    tipo_productor = Column(Text)
    fecha = Column(Date)
    hora = Column(Time)
    neto = Column(Numeric)
    iva = Column(Numeric)
    total = Column(Numeric)
    cantidad = Column(Integer)
    forma_pago = Column(Text)
    cargado_en = Column(TIMESTAMP)
    usuario_nombre = Column(Text)

    def __repr__(self):
        return f"<Custodia(id={self.id_custodia_cab}, fecha={self.fecha}, usuario='{self.usuario_nombre}')>"
