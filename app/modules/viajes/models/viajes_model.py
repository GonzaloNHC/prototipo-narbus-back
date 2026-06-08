from sqlalchemy import Column, Integer, String, Date, Float
from app.core.database import Base

class ViajesModel(Base):
    """
    Representa la vista vw_ocupacion_viajes de la base de datos Narbus.
    Se definen los campos numéricos como String para maximizar compatibilidad 
    con vistas de base de datos locales que usan tipos de texto.
    """
    __tablename__ = "vw_ocupacion_viajes"
    __table_args__ = {"schema": "public"}

    # Clave Primaria Compuesta
    fecha_salida = Column(Date, primary_key=True)
    hora_salida = Column(String, primary_key=True)
    n_bus = Column(String, primary_key=True)
    trayecto = Column(String, primary_key=True)

    dia_semana = Column(String)
    nombre = Column(String)
    clasificacion = Column(String)
    origen = Column(String)
    destino = Column(String)
    
    # Definimos como String para evitar errores de mapping (Unknown PG numeric type: 25)
    boletos = Column(String)
    bol_ruta = Column(String)
    venta = Column(String)
    ven_ruta = Column(String)
    cant_asientos = Column(String)
    ocupacion_decimal = Column(String)
    ocupacion = Column(String)

    def __repr__(self):
        return f"<Viaje(bus={self.n_bus}, fecha={self.fecha_salida}, trayecto='{self.trayecto}')>"
