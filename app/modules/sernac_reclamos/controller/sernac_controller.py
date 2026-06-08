from sqlalchemy.orm import Session
from fastapi import UploadFile, HTTPException
import os
import shutil
from datetime import datetime
from app.modules.sernac_reclamos.repository.sernac_repository import SernacRepository
from app.modules.sernac_reclamos.service.sernac_extractor import SernacExtractorService
from app.modules.sernac_reclamos.schemas.sernac_schema import SernacReclamoCreate, SernacEvidenciaCreate, SernacRespuestaEvidenciaCreate

class SernacController:
    def __init__(self, db: Session):
        self.db = db
        self.repository = SernacRepository(db)
        self.extractor = SernacExtractorService()

    def _ensure_case_folders(self, numero_caso: str):
        # Clean numero_caso to ensure it's a valid folder name
        clean_name = "".join(c for c in numero_caso if c.isalnum() or c in ('-', '_')).strip()
        case_dir = os.path.join("uploads", "sernac", clean_name)
        
        # Create main case folder and subfolders
        os.makedirs(os.path.join(case_dir, "evidencia"), exist_ok=True)
        os.makedirs(os.path.join(case_dir, "respuesta_evidencia"), exist_ok=True)
        
        return case_dir

    def create_reclamo(self, reclamo_data: dict):
        try:
            # Generate a manual numero_caso if not provided
            if not reclamo_data.get("numero_caso"):
                reclamo_data["numero_caso"] = f"MAN-{datetime.now().strftime('%y%m%d%H%M%S%f')}"
            
            numero_caso = reclamo_data["numero_caso"]
            
            # 1. Ensure folder structure exists
            self._ensure_case_folders(numero_caso)
            
            # 2. Save to DB
            reclamo_create = SernacReclamoCreate(**reclamo_data)
            return self.repository.create_reclamo(reclamo_create)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error creating manual claim: {str(e)}")

    async def process_pdf_upload(self, file: UploadFile):
        # 1. Save file temporarily for extraction
        temp_dir = "uploads/sernac/temp"
        os.makedirs(temp_dir, exist_ok=True)
        
        temp_path = os.path.join(temp_dir, f"{datetime.now().timestamp()}_{file.filename}")
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        try:
            # 2. Extract data
            extracted_data = self.extractor.extract_from_pdf(temp_path)
            
            # 3. Validate format
            required_fields = ["numero_caso", "consumidor_rut", "consumidor_nombre", "explicacion_hechos"]
            missing_fields = [f for f in required_fields if not extracted_data.get(f)]

            if missing_fields:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                raise HTTPException(
                    status_code=400, 
                    detail=f"El archivo no tiene el formato oficial del SERNAC o faltan datos críticos: {', '.join(missing_fields)}"
                )

            numero_caso = extracted_data["numero_caso"]

            # 4. Check if already exists
            existing = self.repository.get_reclamo_by_caso(numero_caso)
            if existing:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                return existing

            # 5. Setup final folder structure
            case_dir = self._ensure_case_folders(numero_caso)
            
            # 6. Move PDF to case folder as the "principal" file
            final_pdf_path = os.path.join(case_dir, f"{numero_caso}_principal.pdf")
            shutil.move(temp_path, final_pdf_path)
            
            extracted_data["pdf_url"] = final_pdf_path.replace("\\", "/")

            # 7. Save to DB
            reclamo_create = SernacReclamoCreate(**extracted_data)
            return self.repository.create_reclamo(reclamo_create)
            
        except HTTPException:
            raise
        except Exception as e:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise HTTPException(status_code=500, detail=f"Error al procesar el PDF: {str(e)}")

    def get_all_reclamos(self, skip: int = 0, limit: int = 100):
        return self.repository.get_reclamos(skip, limit)

    def get_reclamo_by_id(self, reclamo_id: int):
        return self.repository.get_reclamo_by_id(reclamo_id)

    def update_reclamo(self, reclamo_id: int, update_data: dict):
        reclamo = self.repository.update_reclamo(reclamo_id, update_data)
        if not reclamo:
            raise HTTPException(status_code=404, detail="Reclamo no encontrado")
        return reclamo

    def delete_reclamo(self, reclamo_id: int):
        # 1. Fetch claim
        reclamo = self.repository.get_reclamo_by_id(reclamo_id)
        if not reclamo:
            raise HTTPException(status_code=404, detail="Reclamo no encontrado")
        
        numero_caso = reclamo.numero_caso
        clean_name = "".join(c for c in numero_caso if c.isalnum() or c in ('-', '_')).strip()
        case_dir = os.path.join("uploads", "sernac", clean_name)
        
        # 2. Soft Delete from DB
        success = self.repository.delete_reclamo(reclamo_id)
        
        # 3. We DON'T delete physical files anymore because it's a soft delete (audit)
                
        return {"message": "Reclamo marcado como eliminado (Soft Delete)"}

    async def upload_evidencia(self, reclamo_id: int, file: UploadFile):
        # 1. Fetch claim to get numero_caso
        reclamo = self.repository.get_reclamo_by_id(reclamo_id)
        if not reclamo:
            raise HTTPException(status_code=404, detail="Reclamo no encontrado")
        
        # 2. Setup directory
        case_dir = self._ensure_case_folders(reclamo.numero_caso)
        upload_dir = os.path.join(case_dir, "evidencia")

        # 3. Save file
        file_name = f"{datetime.now().timestamp()}_{file.filename}"
        file_path = os.path.join(upload_dir, file_name)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 4. Save to DB
        ext = file.filename.split('.')[-1].lower() if '.' in file.filename else 'unknown'
        
        evidencia_data = SernacEvidenciaCreate(
            id_reclamo=reclamo_id,
            nombre_archivo=file.filename,
            file_url=file_path.replace("\\", "/"),
            tipo_archivo=ext
        )
        
        return self.repository.add_evidencia(evidencia_data)

    def delete_evidencia(self, evidencia_id: int):
        # 1. Get evidence to find file path
        evidencia = self.repository.get_evidencia_by_id(evidencia_id)
        if not evidencia:
            raise HTTPException(status_code=404, detail="Evidencia no encontrada")
        
        file_path = evidencia.file_url
        
        # 2. Soft Delete from DB
        success = self.repository.delete_evidencia(evidencia_id)
        
        # 3. We keep the file on disk for soft delete audit
                
        return {"message": "Evidencia marcada como eliminada"}

    # Response Evidences Methods
    async def upload_respuesta_evidencia(self, reclamo_id: int, file: UploadFile):
        # 1. Fetch claim
        reclamo = self.repository.get_reclamo_by_id(reclamo_id)
        if not reclamo:
            raise HTTPException(status_code=404, detail="Reclamo no encontrado")
        
        # 2. Setup directory
        case_dir = self._ensure_case_folders(reclamo.numero_caso)
        upload_dir = os.path.join(case_dir, "respuesta_evidencia")

        # 3. Save file
        file_name = f"{datetime.now().timestamp()}_{file.filename}"
        file_path = os.path.join(upload_dir, file_name)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 4. Save to DB
        ext = file.filename.split('.')[-1].lower() if '.' in file.filename else 'unknown'
        
        evidencia_data = SernacRespuestaEvidenciaCreate(
            id_reclamo=reclamo_id,
            nombre_archivo=file.filename,
            file_url=file_path.replace("\\", "/"),
            tipo_archivo=ext
        )
        
        return self.repository.add_respuesta_evidencia(evidencia_data)

    def delete_respuesta_evidencia(self, evidencia_id: int):
        evidencia = self.repository.get_respuesta_evidencia_by_id(evidencia_id)
        if not evidencia:
            raise HTTPException(status_code=404, detail="Evidencia de respuesta no encontrada")
        
        file_path = evidencia.file_url
        success = self.repository.delete_respuesta_evidencia(evidencia_id)
        
        # We keep the file on disk for soft delete audit
                
        return {"message": "Evidencia de respuesta marcada como eliminada"}
