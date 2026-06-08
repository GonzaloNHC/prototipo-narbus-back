from sqlalchemy.orm import Session
from datetime import date
from typing import Optional
from app.modules.petroleo.service.petroleo_service import PetroleoService

class PetroleoController:
    @staticmethod
    def get_bus_report(db: Session, n_bus: str, start_date: Optional[date] = None, end_date: Optional[date] = None):
        """
        Orquesta el flujo de obtención del reporte de un bus.
        """
        return PetroleoService.get_bus_report(db, n_bus, start_date, end_date)

    @staticmethod
    def get_comparison_report(db: Session, n_bus1: str, n_bus2: str, start_date: Optional[date] = None, end_date: Optional[date] = None):
        """
        Orquesta el comparativo entre dos buses.
        """
        return PetroleoService.get_comparison_report(db, n_bus1, n_bus2, start_date, end_date)

    @staticmethod
    def get_general_report(db: Session, start_date: Optional[date] = None, end_date: Optional[date] = None, skip: int = 0, limit: int = 200):
        """
        Orquesta el flujo de obtención del reporte general de flota con paginación.
        """
        return PetroleoService.get_general_report(db, start_date, end_date, skip=skip, limit=limit)

    @staticmethod
    def get_report_by_clasificacion(db: Session, clasificacion: str, start_date: Optional[date] = None, end_date: Optional[date] = None, skip: int = 0, limit: int = 50):
        """
        Orquesta el flujo de obtención del reporte filtrado por clasificación.
        """
        return PetroleoService.get_report_by_clasificacion(db, clasificacion, start_date, end_date, skip=skip, limit=limit)

    @staticmethod
    def get_scania_report(db: Session, vehiculo: Optional[str] = None, start_date: Optional[date] = None, end_date: Optional[date] = None, skip: int = 0, limit: int = 1000):
        """
        Orquesta la obtención de datos de telemetría Scania con paginación.
        """
        return PetroleoService.get_scania_report(db, vehiculo, start_date, end_date, skip=skip, limit=limit)
