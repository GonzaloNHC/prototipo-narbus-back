from sqlalchemy import Column, Integer, String, Date, Numeric, TIMESTAMP, ForeignKey, Text, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Empresa(Base):
    __tablename__ = "empresas"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255), nullable=False, unique=True)
    rut = Column(String(20), nullable=False, unique=True)
    fecha_creacion = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    registros_caja = relationship("Caja", back_populates="empresa")
    registros_fondo = relationship("FondoRendirAgencia", back_populates="empresa")
    registros_bancos = relationship("Banco", back_populates="empresa")

class Caja(Base):
    __tablename__ = "caja"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    empresa_id = Column(Integer, ForeignKey("public.empresas.id", ondelete="RESTRICT"), nullable=False)
    
    fecha = Column(Date)
    numero = Column(String(100))
    tipo = Column(String(100))
    descripcion = Column(Text)
    
    debito = Column(Numeric(15, 2), default=0)
    credito = Column(Numeric(15, 2), default=0)
    deudor = Column(Numeric(15, 2), default=0)
    acreedor = Column(Numeric(15, 2), default=0)
    
    fecha_importacion = Column(TIMESTAMP, server_default=func.now())

    empresa = relationship("Empresa", back_populates="registros_caja")

class FondoRendirAgencia(Base):
    __tablename__ = "fondo_rendir_agencia"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    empresa_id = Column(Integer, ForeignKey("public.empresas.id", ondelete="RESTRICT"), nullable=False)
    
    fecha = Column(Date)
    numero = Column(String(100))
    tipo = Column(String(100))
    descripcion = Column(Text)
    
    debito = Column(Numeric(15, 2), default=0)
    credito = Column(Numeric(15, 2), default=0)
    deudor = Column(Numeric(15, 2), default=0)
    acreedor = Column(Numeric(15, 2), default=0)
    
    fecha_importacion = Column(TIMESTAMP, server_default=func.now())

    empresa = relationship("Empresa", back_populates="registros_fondo")

class Banco(Base):
    __tablename__ = "bancos"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    empresa_id = Column(Integer, ForeignKey("public.empresas.id", ondelete="RESTRICT"), nullable=False)
    
    cuenta_contable = Column(String(50), nullable=False)
    
    fecha = Column(Date)
    numero = Column(String(100))
    tipo = Column(String(100))
    descripcion = Column(Text)
    
    debito = Column(Numeric(15, 2), default=0)
    credito = Column(Numeric(15, 2), default=0)
    deudor = Column(Numeric(15, 2), default=0)
    acreedor = Column(Numeric(15, 2), default=0)
    
    fecha_importacion = Column(TIMESTAMP, server_default=func.now())

    empresa = relationship("Empresa", back_populates="registros_bancos")

# --- Nuevos Modelos Esquema RAW ---

class EmpresaRaw(Base):
    __tablename__ = "empresas"
    __table_args__ = {"schema": "raw"}

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255), nullable=False, unique=True)
    rut = Column(String(20), nullable=False, unique=True)
    fecha_creacion = Column(TIMESTAMP, server_default=func.now())

    movimientos = relationship("InformeAnalisisMensual", back_populates="empresa")

class InformeAnalisisMensual(Base):
    __tablename__ = "informe_analisis_mensual"
    __table_args__ = {"schema": "raw"}

    id_movimiento = Column(Integer, primary_key=True, index=True)
    empresa_id = Column(Integer, ForeignKey("raw.empresas.id", ondelete="RESTRICT"), nullable=False)
    
    # Información del período
    fecha_subida = Column(Date)
    periodo_inicio = Column(Date)
    periodo_fin = Column(Date)
    mes = Column(Integer)
    anio = Column(Integer)
    
    # Información de carga
    archivo_origen = Column(Text)
    fecha_subida = Column(TIMESTAMP, server_default=func.now())
    
    # Datos del informe
    cuenta = Column(String(50))
    descripcion = Column(Text)
    fecha = Column(Date)
    tipo = Column(String(100))
    numero = Column(Integer)
    
    id_ficha = Column(String(50))
    ficha = Column(Text)
    
    cargo = Column(Numeric(15, 2), default=0)
    abono = Column(Numeric(15, 2), default=0)
    saldo = Column(Numeric(15, 2), default=0)
    
    codigo_doc = Column(String(100))
    documento = Column(Text)
    vencimiento = Column(Date)
    numero_doc = Column(Integer)
    
    tipo_mov = Column(String(100))
    serie = Column(String(100))
    numero_mov = Column(String(100))
    moneda_ref = Column(String(50))
    
    codigo_doc_pago = Column(String(100))
    doc_pago = Column(Text)
    numero_doc_pago = Column(String(100))
    serie_doc_pago = Column(String(100))
    
    comentario = Column(Text)

    empresa = relationship("EmpresaRaw", back_populates="movimientos")
