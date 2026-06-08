from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class SernacReclamoModel(Base):
    __tablename__ = "sernac_reclamos"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    numero_caso = Column(String, unique=True, index=True)
    fecha_ingreso = Column(DateTime, nullable=True)
    
    # Datos de la persona consumidora
    consumidor_nombre = Column(String, nullable=True)
    consumidor_apellido = Column(String, nullable=True)
    consumidor_rut = Column(String, nullable=True)
    consumidor_direccion = Column(String, nullable=True)
    consumidor_comuna = Column(String, nullable=True)
    consumidor_region = Column(String, nullable=True)
    consumidor_telefono = Column(String, nullable=True)
    consumidor_celular = Column(String, nullable=True)
    consumidor_email = Column(String, nullable=True)
    
    # Detalles del hecho
    fecha_hecho = Column(DateTime, nullable=True)
    boleta_contrato = Column(String, nullable=True)
    medio_pago = Column(String, nullable=True)
    tramo_precio = Column(String, nullable=True)
    tramo_monto_adicional = Column(String, nullable=True)
    se_comunico_con_empresa = Column(String, nullable=True) # "Sí" / "No"
    respuesta_empresa = Column(Text, nullable=True)
    
    # Explicación y soluciones
    explicacion_hechos = Column(Text, nullable=True)
    solucion_solicitada_1 = Column(Text, nullable=True)
    solucion_solicitada_2 = Column(Text, nullable=True)
    
    # Metadata del archivo
    pdf_url = Column(String, nullable=True)
    fecha_creacion = Column(DateTime, nullable=True)
    clasificacion = Column(String, nullable=True, default="No asignado")
    id_pasaje = Column(String, nullable=True, unique=True)
    resolucion = Column(Text, nullable=True) # Respuesta oficial de la empresa
    estado = Column(Boolean, default=True, nullable=False)

    # Relationships
    evidencias = relationship(
        "SernacEvidenciaModel",
        primaryjoin="and_(SernacReclamoModel.id==SernacEvidenciaModel.id_reclamo, SernacEvidenciaModel.estado==True)",
        back_populates="reclamo",
        cascade="all, delete-orphan"
    )
    evidencias_respuesta = relationship(
        "SernacRespuestaEvidenciaModel",
        primaryjoin="and_(SernacReclamoModel.id==SernacRespuestaEvidenciaModel.id_reclamo, SernacRespuestaEvidenciaModel.estado==True)",
        back_populates="reclamo",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<SernacReclamo(id={self.id}, numero_caso='{self.numero_caso}', consumidor='{self.consumidor_nombre}')>"

class SernacEvidenciaModel(Base):
    __tablename__ = "sernac_evidencias"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    id_reclamo = Column(Integer, ForeignKey("public.sernac_reclamos.id", ondelete="CASCADE"), nullable=False)
    nombre_archivo = Column(String(255), nullable=False)
    file_url = Column(Text, nullable=False)
    tipo_archivo = Column(String(50), nullable=True)
    fecha_subida = Column(DateTime, default=datetime.now)
    estado = Column(Boolean, default=True, nullable=False)

    # Relationship to the claim
    reclamo = relationship("SernacReclamoModel", back_populates="evidencias")

    def __repr__(self):
        return f"<SernacEvidencia(id={self.id}, nombre='{self.nombre_archivo}', tipo='{self.tipo_archivo}')>"

class SernacRespuestaEvidenciaModel(Base):
    __tablename__ = "sernac_respuesta_evidencias"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    id_reclamo = Column(Integer, ForeignKey("public.sernac_reclamos.id", ondelete="CASCADE"), nullable=False)
    nombre_archivo = Column(String(255), nullable=False)
    file_url = Column(Text, nullable=False)
    tipo_archivo = Column(String(50), nullable=True)
    fecha_subida = Column(DateTime, default=datetime.now)
    estado = Column(Boolean, default=True, nullable=False)

    # Relationship to the claim
    reclamo = relationship("SernacReclamoModel", back_populates="evidencias_respuesta")

    def __repr__(self):
        return f"<SernacRespuestaEvidencia(id={self.id}, nombre='{self.nombre_archivo}', tipo='{self.tipo_archivo}')>"
