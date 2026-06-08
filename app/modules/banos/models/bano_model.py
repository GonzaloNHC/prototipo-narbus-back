from sqlalchemy import Column, Integer, String, Date, Float, BigInteger, TIMESTAMP, Numeric, Text, Time
from app.core.database import Base

class BanoModel(Base):
    """
    Representa la tabla baños de la base de datos Narbus.
    """
    __tablename__ = "baños"
    __table_args__ = {"schema": "public"}

    id_baño = Column(Integer, primary_key=True, index=True)
    agencia = Column(Text)
    tipo_productor = Column(Text)
    fecha = Column(Date)
    hora = Column(Time)
    neto = Column(Numeric)
    iva = Column(Numeric)
    total = Column(Numeric)
    forma_pago = Column(Text)
    id_boletero = Column(Integer)
    usuario_nombre = Column(Text)
    cargado_en = Column(TIMESTAMP)

    def __repr__(self):
        return f"<Bano(id={self.id_baño}, fecha={self.fecha}, usuario='{self.usuario_nombre}')>"
