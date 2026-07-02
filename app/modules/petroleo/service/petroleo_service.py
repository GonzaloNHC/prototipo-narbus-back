import re
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional, List, Dict, Any, Set
from app.modules.petroleo.repository.petroleo_repository import PetroleoRepository

class PetroleoService:
    MAX_KM_POR_CARGA = 5000.0
    MAX_KM_SIN_VIAJES = 1500.0
    MARGEN_KM_SOBRE_VIAJES = 1.6
    HOLGURA_KM_SOBRE_VIAJES = 120.0

    @staticmethod
    def _km_operacional_valido(value: Any, distancia_teorica: float = 0.0) -> bool:
        km = float(value or 0)
        if km <= 0:
            return False

        distancia = float(distancia_teorica or 0)
        if distancia > 0:
            limite_por_viajes = max(
                250.0,
                (distancia * PetroleoService.MARGEN_KM_SOBRE_VIAJES) + PetroleoService.HOLGURA_KM_SOBRE_VIAJES,
            )
            return km <= min(PetroleoService.MAX_KM_POR_CARGA, limite_por_viajes)

        return km <= PetroleoService.MAX_KM_SIN_VIAJES

    @staticmethod
    def get_bus_report(db: Session, n_bus: str, start_date: Optional[date] = None, end_date: Optional[date] = None) -> Optional[Dict[str, Any]]:
        """
        Calcula el reporte específico para un bus determinado usando la vista de carga detallada.
        """
        detalles_raw = PetroleoRepository.get_by_n_bus(db, n_bus, start_date, end_date)
        
        if not detalles_raw:
            return None
            
        detalles = PetroleoService._map_cargas_to_entries(db, detalles_raw, start_date)
        
        total_litros = sum(d["litros_cargados"] for d in detalles)
        total_km = sum(d["km_recorridos"] for d in detalles)
        gasto_acumulado = sum(d["total_precio"] for d in detalles)
        
        rend_promedio = total_km / total_litros if total_litros > 0 else 0
        
        return {
            "bus_id": getattr(detalles_raw[0], "bus_id", None),
            "n_bus": n_bus,
            "patente": detalles_raw[0].patente,
            "total_litros": round(total_litros, 2),
            "total_km": round(total_km, 2),
            "rendimiento_promedio": round(rend_promedio, 3),
            "gasto_total_acumulado": round(gasto_acumulado, 2),
            "detalles": detalles
        }

    @staticmethod
    def get_comparison_report(db: Session, n_bus1: str, n_bus2: str, start_date: Optional[date] = None, end_date: Optional[date] = None) -> Dict[str, Any]:
        """
        Obtiene los reportes de dos buses distintos para realizar un comparativo (Versus).
        """
        report1 = PetroleoService.get_bus_report(db, n_bus1, start_date, end_date)
        report2 = PetroleoService.get_bus_report(db, n_bus2, start_date, end_date)
        
        return {
            "bus1": report1,
            "bus2": report2
        }

    @staticmethod
    def get_general_report(db: Session, start_date: Optional[date] = None, end_date: Optional[date] = None, skip: int = 0, limit: Optional[int] = 200) -> List[Dict[str, Any]]:
        """
        Retorna la lista pura de todas las cargas de la vista detallada.
        Si limit es None, trae todos los registros que coincidan con el rango.
        """
        from datetime import date, timedelta
        if not start_date and not end_date:
            start_date = date.today() - timedelta(days=30)
            
        cargas_raw = PetroleoRepository.get_all_cargas(db, start_date, end_date, skip=skip, limit=limit + 1)
        
        datos = PetroleoService._map_cargas_to_entries(db, cargas_raw, start_date)
        
        if len(datos) > limit:
            datos = datos[:limit]
            
        return datos

    @staticmethod
    def get_report_by_clasificacion(db: Session, clasificacion: str, start_date: Optional[date] = None, end_date: Optional[date] = None, skip: int = 0, limit: int = 200) -> List[Dict[str, Any]]:
        """
        Retorna el informe filtrado por clasificación de ruta.
        Si no se especifican fechas, se filtran los últimos 30 días por defecto.
        """
        from datetime import date, timedelta
        if not start_date and not end_date:
            start_date = date.today() - timedelta(days=30)

        cargas_raw = PetroleoRepository.get_by_clasificacion(db, clasificacion, start_date, end_date, skip=skip, limit=limit)
        return PetroleoService._map_cargas_to_entries(db, cargas_raw, start_date)

    @staticmethod
    def _map_cargas_to_entries(db: Session, cargas_raw: List[Any], start_date: Optional[date] = None) -> List[Dict[str, Any]]:
        """
        Helper privado para mapear los modelos de carga detallada a diccionarios.
        Calcula rendimientos fila por fila (self-contained) para consistencia visual.
        """
        # Prefetch the latest odometers before start_date for all buses in a single query (batching)
        prefetched_odos = {}
        if start_date:
            from sqlalchemy import text
            query = text("""
                SELECT DISTINCT ON (coalesce(bus_id, 0), n_bus) 
                       bus_id, n_bus, odometro 
                FROM public.mvw_carga_detallada 
                WHERE fecha_hora_carga < :start_date 
                  AND odometro IS NOT NULL 
                  AND odometro > 0
                ORDER BY coalesce(bus_id, 0), n_bus, fecha_hora_carga DESC
            """)
            try:
                rows = db.execute(query, {"start_date": start_date}).fetchall()
                for r in rows:
                    prefetched_odos[(r[0], r[1])] = float(r[2])
            except Exception as e:
                # Fallback to empty if there's any query issue
                print(f"[OPTIMIZATION WARNING] Failed to prefetch odometers: {e}")

        datos = []
        for i, c in enumerate(cargas_raw):
            # 1. Variables base del modelo actual
            bus_id = getattr(c, "bus_id", None)
            odometro_val = getattr(c, "odometro", 0)
            km_recorridos_val = getattr(c, "km_recorridos", 0)
            litros_val = float(getattr(c, "litros_cargados", 0) or 0)
            total_precio_val = getattr(c, "total_precio", 0)
            empresa_ruta_val = getattr(c, "empresa_ruta", None)
            clasificacion_ruta_val = getattr(c, "clasificacion_ruta", None)
            es_estanque_lleno_val = getattr(c, "es_estanque_lleno", "N/A")
            region_donde_cargo_val = getattr(c, "region_donde_cargo", "N/A")
            rutas_realizadas_val = getattr(c, "rutas_realizadas", None)
            total_viajes_periodo_val = getattr(c, "total_viajes_periodo", 0)

            # 2. Procesar Viajes asociados a esta carga
            viajes_list = []
            normalized_rutas_set = set()
            distancia_teorica = 0.0
            
            for v in c.viajes:
                if v.id_viaje is None:
                    continue
                    
                ruta_limpia = PetroleoService._normalize_ruta(v.ruta)
                if ruta_limpia:
                    normalized_rutas_set.add(ruta_limpia)
                
                dist = float(v.distancia_ruta or 0)
                distancia_teorica += dist
                
                viajes_list.append({
                    "id_viaje": v.id_viaje,
                    "fecha_hora_salida": v.fecha_hora_salida,
                    "ruta": ruta_limpia,
                    "empresa_ruta": v.empresa_ruta,
                    "clasificacion": v.clasificacion,
                    "distancia_ruta": dist,
                    "conductor1": v.conductor1,
                    "conductor2": v.conductor2,
                    "auxiliar1": v.auxiliar1
                })
            
            # 3. Cálculo de KM finales (confiando en datos físicos del bus y evitando suposiciones)
            km_final = float(km_recorridos_val or 0)
            if km_final <= 0:
                n_bus_val = getattr(c, "n_bus", None)
                prev_odo = None

                # First scan loaded charges in memory (sorted DESC by date)
                for prev in cargas_raw[i + 1:]:
                    same_bus_id = bus_id is not None and getattr(prev, "bus_id", None) == bus_id
                    same_n_bus = n_bus_val and str(getattr(prev, "n_bus", "")).strip() == str(n_bus_val).strip()
                    if same_bus_id or same_n_bus:
                        prev_odo = getattr(prev, "odometro", None)
                        if prev_odo:
                            break

                # If not found in loaded charges, look up in prefetched odometers
                if not prev_odo:
                    prev_odo = prefetched_odos.get((bus_id, n_bus_val))

                # Fallback to N+1 query ONLY if prefetched fails and start_date wasn't provided
                if not prev_odo and not start_date and c.fecha_hora_carga:
                    prev_odo_db = PetroleoRepository.get_last_odometro_before(db, bus_id, n_bus_val, c.fecha_hora_carga)
                    if prev_odo_db:
                        prev_odo = prev_odo_db

                if odometro_val and prev_odo:
                    diff = float(odometro_val - prev_odo)
                    if diff > 0:
                        km_final = diff

                if km_final <= 0 and 0 < distancia_teorica <= PetroleoService.MAX_KM_POR_CARGA:
                    km_final = distancia_teorica

            # 4. Cálculo de Rendimientos (Usando los datos de ESTA misma carga)
            rend_real = km_final / litros_val if litros_val > 0 else 0
            rend_ideal = distancia_teorica / litros_val if litros_val > 0 else 0

            datos.append({
                "id_carga": c.id_carga,
                "bus_id": bus_id,
                "n_bus": c.n_bus,
                "patente": c.patente,
                "fecha_hora_carga": c.fecha_hora_carga,
                "litros_cargados": litros_val,
                "km_recorridos": km_final,
                "odometro": float(odometro_val or 0),
                "total_precio": float(total_precio_val or 0),
                "rutas_realizadas": ", ".join(sorted(list(normalized_rutas_set))) if normalized_rutas_set else rutas_realizadas_val,
                "total_viajes_periodo": total_viajes_periodo_val,
                "empresa_ruta": empresa_ruta_val,
                "clasificacion_ruta": clasificacion_ruta_val,
                "es_estanque_lleno": es_estanque_lleno_val,
                "region_donde_cargo": region_donde_cargo_val,
                "rendimiento_real": round(rend_real, 2),
                "rendimiento_ideal": round(rend_ideal, 2),
                "rendimiento": round(rend_real, 2), # Alias para compatibilidad
                "viajes": viajes_list
            })
        return datos

    @staticmethod
    def _normalize_ruta(name: str) -> str:
        """
        Normaliza el nombre de la ruta:
        1. Limpia horarios y sufijos operativos.
        2. Estandariza delimitadores (espacios/guiones) a un solo guion.
        3. Convierte a mayúsculas para evitar duplicados por minúsculas.
        """
        if not name:
            return name
            
        # 1. Convertir a mayúsculas
        name = name.upper()
        
        # 2. Eliminar horarios (HH:MM o HH.MM)
        # Se usa (?<!\s)(?=(\s+))\1 para evitar backtracking polinomial
        name = re.sub(r'(?<!\s)(?=(\s+))\1\d{1,2}[:.]\d{2}', '', name)
        
        # 3. Eliminar números correlativos al final (ej: " 1", " 2")
        name = re.sub(r'(?<!\s)(?=(\s+))\1\d+$', '', name)
        
        # 4. Eliminar sufijos comunes (Ignorando mayúsculas/minúsculas)
        suffixes = [
            "DIA", "NOCHE", "SAB", "SABADO", "DOM", "DOMINGO", "OLD", 
            "LOCAL", "DIRECTO", "CAMA", "POR FREIRE", "X FREIRE", 
            "45 MIN", "60 MIN", "DIR", "ESP", "SABADO 11"
        ]
        
        # Construir regex para sufijos al final del string usando grupos atómicos simulados
        suffix_pattern = r'(?<!\s)(?=(\s+))\1(' + '|'.join(re.escape(s) for s in suffixes) + r')$'
        name = re.sub(suffix_pattern, '', name, flags=re.IGNORECASE)
        
        # 5. Estandarizar delimitadores (espacios, puntos, guiones múltiples -> un solo guion)
        name = re.sub(r'[\s\.\-]+', '-', name)
        
        return name.strip('-')

    @staticmethod
    def get_scania_report(db: Session, vehiculo: Optional[str] = None, start_date: Optional[date] = None, end_date: Optional[date] = None, skip: int = 0, limit: int = 1000):
        """
        Obtiene el reporte de datos Scania, filtrado por bus si se solicita.
        """
        data = PetroleoRepository.get_scania_records(db, vehiculo, start_date, end_date, skip, limit)
        return {
            "data": data,
            "total": len(data)
        }



