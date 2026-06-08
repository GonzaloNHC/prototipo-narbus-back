from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class UsuarioModel(Base):
    __tablename__ = "usuarios"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    correo = Column(String(120), unique=True, nullable=False)
    contraseña = Column(String(200), nullable=False)
    rol = Column(String(50), nullable=True)
    descripcion = Column(String, nullable=True)
    edad = Column(Integer, nullable=True)
    estado = Column(Boolean, default=True, nullable=False)

