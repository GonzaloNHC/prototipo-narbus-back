# -*- coding: utf-8 -*-
from sqlalchemy import Column, Integer, String, Text, Date, Numeric, ForeignKey
from app.core.database import Base

class ObjetoModel(Base):
    """
    Representa la tabla public.objetos.
    Guarda los repuestos, insumos o servicios que se compran o consumen.
    """
    __tablename__ = "objetos"
    __table_args__ = {"schema": "public"}

    id_objeto = Column(Integer, primary_key=True)
    descripcion = Column(Text, nullable=True)
    parte = Column(Text, nullable=True)
    clasificacion1 = Column(String, nullable=True)
    clasificacion2 = Column(String, nullable=True)
    fabricante = Column(String, nullable=True)
    modelo = Column(String, nullable=True)

    def __repr__(self):
        return f"<Objeto(id_objeto={self.id_objeto}, descripcion='{self.descripcion[:30]}')>"


class ConsumoModel(Base):
    """
    Representa la tabla public.consumos (compras/consumos de taller).
    """
    __tablename__ = "consumos"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_objeto = Column(Integer, ForeignKey("public.objetos.id_objeto"), nullable=True)
    id_bus1 = Column(Integer, nullable=True)
    id_bus2 = Column(Integer, nullable=True)
    id_bus3 = Column(Integer, nullable=True)
    ciudad_consumo = Column(String(100), nullable=True)
    fecha_compra = Column(Date, nullable=True)
    orden_compra = Column(Text, nullable=True)
    cantidad = Column(Numeric, nullable=True)
    neto = Column(Numeric, nullable=True)
    iva = Column(Numeric, nullable=True)
    c_iva = Column(Numeric, nullable=True)
    total_c_i = Column(Numeric, nullable=True)
    destino = Column(String(100), nullable=True)
    fecha_consumo = Column(Date, nullable=True)
    n_factura = Column(Text, nullable=True)
    comentario = Column(Text, nullable=True)

    def __repr__(self):
        return f"<Consumo(id={self.id}, id_objeto={self.id_objeto}, total_c_i={self.total_c_i})>"
