from sqlalchemy.orm import Session, selectinload
from sqlalchemy import func, or_, cast, Integer, Date
from app.modules.petroleo.models.petroleo_model import PetroleoModel
from app.modules.petroleo.models.carga_detallada_model import CargaDetalladaModel
from app.modules.petroleo.models.carga_detallada_viajes_model import CargaDetalladaViajesModel
from app.modules.petroleo.models.scania_model import ScaniaModel
from datetime import date
from typing import Optional, List, Any

class PetroleoRepository:
    @staticmethod
    def get_by_n_bus(db: Session, n_bus: str, start_date: Optional[date] = None, end_date: Optional[date] = None) -> List[CargaDetalladaModel]:
        query = db.query(CargaDetalladaModel).options(selectinload(CargaDetalladaModel.viajes)).filter(
            CargaDetalladaModel.n_bus == n_bus
        )
        if start_date:
            query = query.filter(cast(CargaDetalladaModel.fecha_hora_carga, Date) >= start_date)
        if end_date:
            query = query.filter(cast(CargaDetalladaModel.fecha_hora_carga, Date) <= end_date)
        return query.order_by(CargaDetalladaModel.fecha_hora_carga.desc()).all()

    @staticmethod
    def get_all_cargas(db: Session, start_date: Optional[date] = None, end_date: Optional[date] = None, skip: int = 0, limit: int = 200) -> List[CargaDetalladaModel]:
        """
        Obtiene todas las cargas de la vista para el reporte general.
        """
        query = db.query(CargaDetalladaModel).options(selectinload(CargaDetalladaModel.viajes))
        if start_date:
            query = query.filter(cast(CargaDetalladaModel.fecha_hora_carga, Date) >= start_date)
        if end_date:
            query = query.filter(cast(CargaDetalladaModel.fecha_hora_carga, Date) <= end_date)
        return query.order_by(CargaDetalladaModel.fecha_hora_carga.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_by_clasificacion(db: Session, clasificacion: str, start_date: Optional[date] = None, end_date: Optional[date] = None, skip: int = 0, limit: int = 200) -> List[CargaDetalladaModel]:
        """
        Obtiene las cargas filtradas por clasificación de ruta.
        """
        query = db.query(CargaDetalladaModel).options(selectinload(CargaDetalladaModel.viajes))
        if start_date:
            query = query.filter(cast(CargaDetalladaModel.fecha_hora_carga, Date) >= start_date)
        if end_date:
            query = query.filter(cast(CargaDetalladaModel.fecha_hora_carga, Date) <= end_date)
        return query.order_by(CargaDetalladaModel.fecha_hora_carga.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_scania_records(db: Session, vehiculo: Optional[str] = None, start_date: Optional[date] = None, end_date: Optional[date] = None, skip: int = 0, limit: int = 1000):
        """
        Consulta de registros de Scania con filtro de vehículo opcional.
        """
        query = db.query(ScaniaModel)
        if vehiculo:
            query = query.filter(ScaniaModel.vehiculo == vehiculo)
        
        if start_date:
            query = query.filter(ScaniaModel.fecha_reporte >= start_date)
        if end_date:
            query = query.filter(ScaniaModel.fecha_reporte <= end_date)
            
        return query.order_by(ScaniaModel.fecha_reporte.desc()).offset(skip).limit(limit).all()





    @staticmethod
    def get_last_odometro_before(db: Session, bus_id: Optional[int], n_bus: Optional[str], before_date: Any) -> Optional[float]:
        """
        Obtiene el último odómetro registrado para un bus antes de una fecha determinada.
        """
        bus_filters = []
        if bus_id is not None:
            bus_filters.append(CargaDetalladaModel.bus_id == bus_id)
        if n_bus:
            bus_filters.append(CargaDetalladaModel.n_bus == str(n_bus))

        if not bus_filters:
            return None

        result = db.query(CargaDetalladaModel.odometro).filter(
            or_(*bus_filters),
            CargaDetalladaModel.fecha_hora_carga < before_date
        ).order_by(CargaDetalladaModel.fecha_hora_carga.desc()).first()
        
        return float(result[0]) if result and result[0] else None
