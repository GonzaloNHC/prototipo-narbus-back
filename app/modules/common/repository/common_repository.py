from sqlalchemy.orm import Session
from sqlalchemy import func, asc
from app.modules.viajes.models.viajes_model import ViajesModel
from app.modules.viajes.models.entidades_model import ConductoresModel, BusesModel
import re

class CommonRepository:
    @staticmethod
    def get_conductores(db: Session):
        results = db.query(
            ConductoresModel.id,
            ConductoresModel.nombre,
            ConductoresModel.apellido
        ).filter(ConductoresModel.nombre != None).order_by(asc(ConductoresModel.nombre)).all()
        
        cleaned = []
        seen = set()
        for r in results:
            nombre = r.nombre.strip() if r.nombre else ""
            apellido = r.apellido.strip() if r.apellido else ""
            
            # Limpiar saltos de línea y múltiples espacios por un solo espacio
            nombre = " ".join(nombre.split())
            apellido = " ".join(apellido.split())
            
            if not nombre and not apellido:
                continue
                
            # Formatear el nombre completo para control de duplicados
            full_name = f"{nombre} {apellido}".strip().upper()
            if full_name in seen:
                continue
            seen.add(full_name)
            
            cleaned.append({
                "id": r.id,
                "nombre": nombre,
                "apellido": apellido
            })
            
        # Ordenar por nombre limpio de forma insensible a mayúsculas
        cleaned.sort(key=lambda x: x["nombre"].upper())
        return cleaned

    @staticmethod
    def get_buses(db: Session):
        return db.query(
            BusesModel.id,
            BusesModel.n_bus,
            BusesModel.patente
        ).filter(BusesModel.n_bus != None).order_by(asc(BusesModel.n_bus)).all()

    @staticmethod
    def get_trayectos(db: Session):
        # Obtenemos origen y destino únicos desde la vista de viajes y los concatenamos
        # Se usa upper() para estandarizar y asegurar que no haya duplicados por casing
        results = db.query(
            func.concat(func.upper(ViajesModel.origen), ' - ', func.upper(ViajesModel.destino))
        ).distinct().filter(
            ViajesModel.origen != None,
            ViajesModel.destino != None
        ).order_by(asc(func.concat(func.upper(ViajesModel.origen), ' - ', func.upper(ViajesModel.destino)))).all()
        
        return [r[0] for r in results]

    @staticmethod
    def get_clasificaciones(db: Session):
        # Obtenemos clasificaciones únicas desde la vista de viajes, ignorando servicios especiales puros
        results = db.query(ViajesModel.clasificacion).distinct().filter(
            ViajesModel.clasificacion != None,
            ViajesModel.clasificacion != 'ESPECIAL',
            ViajesModel.clasificacion != 'SERVICIO ESPECIAL'
        ).order_by(asc(ViajesModel.clasificacion)).all()
        return [r.clasificacion for r in results]

    @staticmethod
    def normalize_trayecto_nombre(name: str) -> str:
        """Normaliza una glosa de trayecto eliminando horas y sufijos temporales."""
        if not name: return name
        # 1. Eliminar horas específicas (HH.MM o HH:MM) y lo que siga (ej: 20.30 HRS)
        # Se usa (?<!\s) para evitar el inicio en cada espacio y (?=(\s+))\1 como grupo atómico simulado
        name = re.sub(r'(?<!\s)(?=(\s+))\1\d{1,2}[\.:]\d{2}.*$', '', name, flags=re.IGNORECASE)
        # 2. Eliminar sufijos comunes al final de la cadena
        suffixes_pattern = r'(?<!\s)(?=(\s+))\1(SAB\.?|DOM|TARDE\d?|NOCHE|DIA|ESP(ECIAL)?|DIR(ECTO)?|OLD|SABADO|DOMINGO)(?=(\s*))\3$'
        name = re.sub(suffixes_pattern, '', name, flags=re.IGNORECASE)
        # 3. Eliminar números sueltos al final (ej: " 1", " 2")
        name = re.sub(r'(?<!\s)(?=(\s+))\1[12]$', '', name)
        return name.strip().upper()

    @staticmethod
    def get_trayectos_nombres(db: Session):
        """Retorna la lista completa de nombres únicos normalizados (sin horas ni sufijos de día/turno)."""
        results = db.query(ViajesModel.nombre).distinct().filter(ViajesModel.nombre != None).all()
        normalized_names = set()
        for r in results:
            norm = CommonRepository.normalize_trayecto_nombre(r.nombre)
            if norm:
                normalized_names.add(norm)
        return sorted(list(normalized_names))

    @staticmethod
    def get_horas_salida(db: Session):
        """Retorna la lista única de horas de salida desde la vista de viajes."""
        results = db.query(ViajesModel.hora_salida).distinct().filter(ViajesModel.hora_salida != None).order_by(asc(ViajesModel.hora_salida)).all()
        # Convertimos a string (HH:MM) porque la DB devuelve objetos time y el esquema espera List[str]
        return [r.hora_salida.strftime("%H:%M") if hasattr(r.hora_salida, "strftime") else str(r.hora_salida) for r in results]
