from pydantic import BaseModel
from typing import Dict

class ResumenGeneral(BaseModel):
    # Conteo Temporal
    total_historico: int
    total_mes: int
    total_hoy: int
    
    # Calificaciones (Puntuación Global)
    promedio_global: float
    desglose_promedios: Dict[str, float] # Promedio de Limpieza, Puntualidad, etc.
    
    # Gestión
    reclamos_pendientes: int