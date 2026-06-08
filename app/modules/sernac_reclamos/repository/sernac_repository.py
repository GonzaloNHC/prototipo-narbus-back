from sqlalchemy.orm import Session
from app.modules.sernac_reclamos.models.sernac_model import SernacReclamoModel, SernacEvidenciaModel, SernacRespuestaEvidenciaModel
from app.modules.sernac_reclamos.schemas.sernac_schema import SernacReclamoCreate, SernacEvidenciaCreate, SernacRespuestaEvidenciaCreate
from datetime import datetime

class SernacRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_reclamo(self, reclamo_data: SernacReclamoCreate) -> SernacReclamoModel:
        """Create a new reclamo ensuring the classification field is persisted.

        The incoming Pydantic model may omit the field, in which case we fall back to the default.
        """
        # Extract dict, ensuring default values are present
        data_dict = reclamo_data.model_dump()
        # Ensure classification is present and not None
        if "clasificacion" not in data_dict or data_dict["clasificacion"] is None:
            data_dict["clasificacion"] = getattr(reclamo_data, "clasificacion", None) or "No asignado"
            print("[DEBUG] create_reclamo data_dict:", data_dict)
        try:
            db_reclamo = SernacReclamoModel(**data_dict, fecha_creacion=datetime.now())
            self.db.add(db_reclamo)
            self.db.commit()
            self.db.refresh(db_reclamo)
            return db_reclamo
        except Exception as e:
            from fastapi import HTTPException
            if hasattr(e, "orig") and "unique constraint" in str(e.orig).lower():
                raise HTTPException(status_code=400, detail="Numero de caso ya existe")
            raise HTTPException(status_code=500, detail=str(e))

    def get_reclamos(self, skip: int = 0, limit: int = 100):
        from sqlalchemy import text
        
        # Intentamos la consulta completa con JOINS (datos operacionales)
        sql_complex = text("""
            SELECT 
                r.*,
                s.conductor1,
                s.conductor2,
                s.auxiliar,
                s.nbus as bus,
                s.ruta
            FROM public.sernac_reclamos r
            LEFT JOIN raw.pasajes p ON r.id_pasaje = p.id_pasaje::text
            LEFT JOIN raw.servicios s ON p.id_servicio::text = s.servicio
            WHERE r.estado = true
            ORDER BY r.fecha_creacion DESC
            LIMIT :limit OFFSET :skip
        """)
        
        try:
            result = self.db.execute(sql_complex, {"limit": limit, "skip": skip}).fetchall()
            reclamos = []
            for row in result:
                d = dict(row._mapping)
                # Aseguramos que las listas de evidencias existan para evitar errores de validación
                d.setdefault("evidencias", [])
                d.setdefault("evidencias_respuesta", [])
                reclamos.append(d)
            return reclamos
        except Exception as e:
            print(f"[WARNING] Sernac Join failed, using fallback: {str(e)}")
            sql_simple = text("""
                SELECT * FROM public.sernac_reclamos 
                WHERE estado = true 
                ORDER BY fecha_creacion DESC 
                LIMIT :limit OFFSET :skip
            """)
            result = self.db.execute(sql_simple, {"limit": limit, "skip": skip}).fetchall()
            reclamos = []
            for row in result:
                d = dict(row._mapping)
                # Agregamos campos vacíos para los datos operacionales que no están en la tabla base
                d.update({
                    "conductor1": None, "conductor2": None, "auxiliar": None, 
                    "bus": None, "ruta": None,
                    "evidencias": [], "evidencias_respuesta": []
                })
                reclamos.append(d)
            return reclamos

    def get_reclamo_by_caso(self, numero_caso: str):
        return self.db.query(SernacReclamoModel).filter(SernacReclamoModel.numero_caso == numero_caso, SernacReclamoModel.estado == True).first()

    def get_reclamo_by_id(self, reclamo_id: int):
        return self.db.query(SernacReclamoModel).filter(SernacReclamoModel.id == reclamo_id, SernacReclamoModel.estado == True).first()

    def update_reclamo(self, reclamo_id: int, update_data: dict) -> SernacReclamoModel:
        db_reclamo = self.get_reclamo_by_id(reclamo_id)
        if db_reclamo:
            for key, value in update_data.items():
                if hasattr(db_reclamo, key):
                    setattr(db_reclamo, key, value)
            self.db.commit()
            self.db.refresh(db_reclamo)
        return db_reclamo

    def delete_reclamo(self, reclamo_id: int) -> bool:
        db_reclamo = self.get_reclamo_by_id(reclamo_id)
        if db_reclamo:
            db_reclamo.estado = False
            self.db.commit()
            return True
        return False

    def add_evidencia(self, evidencia_data: SernacEvidenciaCreate) -> SernacEvidenciaModel:
        db_evidencia = SernacEvidenciaModel(**evidencia_data.model_dump())
        self.db.add(db_evidencia)
        self.db.commit()
        self.db.refresh(db_evidencia)
        return db_evidencia

    def get_evidencia_by_id(self, evidencia_id: int):
        return self.db.query(SernacEvidenciaModel).filter(SernacEvidenciaModel.id == evidencia_id, SernacEvidenciaModel.estado == True).first()

    def delete_evidencia(self, evidencia_id: int) -> bool:
        db_evidencia = self.get_evidencia_by_id(evidencia_id)
        if db_evidencia:
            db_evidencia.estado = False
            self.db.commit()
            return True
        return False

    # Respuesta Evidencias
    def add_respuesta_evidencia(self, evidencia_data: SernacRespuestaEvidenciaCreate) -> SernacRespuestaEvidenciaModel:
        db_evidencia = SernacRespuestaEvidenciaModel(**evidencia_data.model_dump())
        self.db.add(db_evidencia)
        self.db.commit()
        self.db.refresh(db_evidencia)
        return db_evidencia

    def get_respuesta_evidencia_by_id(self, evidencia_id: int):
        return self.db.query(SernacRespuestaEvidenciaModel).filter(SernacRespuestaEvidenciaModel.id == evidencia_id, SernacRespuestaEvidenciaModel.estado == True).first()

    def delete_respuesta_evidencia(self, evidencia_id: int) -> bool:
        db_evidencia = self.get_respuesta_evidencia_by_id(evidencia_id)
        if db_evidencia:
            db_evidencia.estado = False
            self.db.commit()
            return True
        return False
