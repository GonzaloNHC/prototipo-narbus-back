from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class SernacEvidenciaModel(Base):
    __tablename__ = "sernac_evidencias"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    id_reclamo = Column(Integer, ForeignKey("public.sernac_reclamos.id", ondelete="CASCADE"), nullable=False)
    nombre_archivo = Column(String(255), nullable=False)
    file_url = Column(Text, nullable=False)
    tipo_archivo = Column(String(50), nullable=True)
    fecha_subida = Column(DateTime, default=datetime.now)

    # Relationship to the claim
    reclamo = relationship("SernacReclamoModel", back_populates="evidencias")

    def __repr__(self):
        return f"<SernacEvidencia(id={self.id}, nombre='{self.nombre_archivo}', tipo='{self.tipo_archivo}')>"
