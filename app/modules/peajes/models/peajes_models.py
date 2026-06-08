from sqlalchemy import Column, Integer, String, Date, Time, Numeric, TIMESTAMP, ForeignKey, Text, func, BigInteger, cast
from sqlalchemy.orm import relationship, foreign
from app.core.database import Base

class Peaje(Base):
    __tablename__ = "peajes"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    nombre_peaje = Column(Text, nullable=False)
    monto_dos_ejes = Column(Numeric, nullable=False)
    monto_mas_de_dos_ejes = Column(String)
    Concesion = Column(String)
    peaje = Column(String)
    
    registros = relationship("PeajeRegistro", back_populates="peaje_info")
    registros2 = relationship("PeajeRegistro2", back_populates="peaje_info")

class RazonSocial(Base):
    __tablename__ = "razones_sociales"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    empresa = Column(String, nullable=False)
    rut = Column(String)

class PeajeRegistro(Base):
    __tablename__ = "peajes_registro"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    patente = Column(String(10))
    fecha = Column(Date, nullable=False)
    hora = Column(Time, nullable=False)
    id_peaje = Column(Integer, ForeignKey("public.peajes.id"), nullable=False)
    categoria = Column(String(50))
    n_documento = Column(String(50))
    monto_credito = Column(Numeric(10, 2))
    monto_debito = Column(Numeric(10, 2))
    monto_total = Column(Numeric(10, 2))
    via = Column(Text)
    operacion = Column(Text)
    tsc = Column(Text)
    sentido = Column(String)
    tipo_vehiculo = Column(String)
    tipo_horario = Column(String)
    observacion = Column(String)
    punto_cobro = Column(String)
    id_viaje = Column(Integer, ForeignKey("public.viajes.id_viaje"))
    origen_raw = Column(String(50))
    archivo = Column(Text)
    fecha_carga_raw = Column(TIMESTAMP)
    tipo_registro = Column(String(20))

    # Relationships
    peaje_info = relationship("Peaje", back_populates="registros")
    # Link to TSC using the tsc (string) column vs id_tarjeta (bigint)
    # Usamos foreign_keys y primaryjoin explícito por la diferencia de tipos si es necesario, 
    # o simplemente declaramos la relación si SQLAlchemy puede manejar el cast implícito.
    tsc_info = relationship("TSC", 
                            primaryjoin="foreign(PeajeRegistro.tsc) == cast(TSC.id_tarjeta, String)",
                            viewonly=True,
                            uselist=False)

    @property
    def nombre_peaje(self):
        return self.peaje_info.nombre_peaje if self.peaje_info else None

class PeajeRegistro2(Base):
    __tablename__ = "peajes_registro2"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    id_bus = Column(Integer, ForeignKey("public.buses.id"))
    fecha = Column(Date)
    hora = Column(Time)
    punto_cobro = Column(String)
    categoria = Column(String)
    monto = Column(Numeric)
    nro_documento = Column(Text)
    empresa = Column(Integer, ForeignKey("public.razones_sociales.id"))
    id_peaje = Column(Integer, ForeignKey("public.peajes.id"))
    id_viaje = Column(Integer, ForeignKey("public.viajes.id_viaje"))

    # Relationships
    peaje_info = relationship("Peaje", back_populates="registros2")
    tsc_info = relationship("TSC",
                            primaryjoin="PeajeRegistro2.id_bus == TSC.id_bus",
                            foreign_keys=[id_bus],
                            viewonly=True,
                            uselist=False)

    @property
    def nombre_peaje(self):
        return self.peaje_info.nombre_peaje if self.peaje_info else None

class TSC(Base):
    __tablename__ = "tsc"
    __table_args__ = {"schema": "public"}

    id_tarjeta = Column(BigInteger, primary_key=True)
    id_bus = Column(Integer, ForeignKey("public.buses.id"), nullable=False)
    concesionaria = Column(String(100))
    patente = Column(Text)
    empresa = Column(Integer, ForeignKey("public.razones_sociales.id"))
    comentario = Column(Text)
