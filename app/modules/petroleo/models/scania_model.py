from sqlalchemy import Column, Integer, String, Numeric, Date, Interval, TIMESTAMP
from app.core.database import Base

class ScaniaModel(Base):
    __tablename__ = "scania"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True)
    vehiculo = Column(String)
    consumo_medio_km_l = Column(Numeric)
    distancia_km = Column(Numeric)
    tiempo_motor = Column(Interval)
    aplic_freno_100 = Column(Numeric)
    aplic_fuertes_freno_100 = Column(Numeric)
    acel_fuerte_100 = Column(Numeric)
    ralenti_pct = Column(Numeric)
    exceso_velocidad_pct = Column(Numeric)
    inercia_pct = Column(Numeric)
    driver_support_pct = Column(Numeric)
    pendientes_pct = Column(Numeric)
    anticipacion_pct = Column(Numeric)
    uso_frenos_pct = Column(Numeric)
    seleccion_marcha_pct = Column(Numeric)
    consumo_diesel_total_litros = Column(Numeric)
    consumo_diesel_ralenti_litros = Column(Numeric)
    tiempo_motor_ralenti = Column(Interval)
    distancia_crucero_km = Column(Numeric)
    aplic_freno_cantidad = Column(Numeric)
    aplic_fuertes_freno_cantidad = Column(Numeric)
    fecha_reporte = Column(Date)
    source_name = Column(String)
    fecha_carga = Column(TIMESTAMP)
