import pdfplumber
import re
from datetime import datetime
from typing import Dict, Any, Optional

class SernacExtractorService:
    @staticmethod
    def extract_from_pdf(pdf_path: str) -> Dict[str, Any]:
        data = {}
        full_text = ""
        
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                full_text += page.extract_text() + "\n"
        
        # Regex mappings for the specific SERNAC form
        patterns = {
            "numero_caso": r"(?:N[º°\.]?\s*CASO|NÚMERO\s*DE\s*CASO|N[º°\.]?\s*EXPEDIENTE):\s*([A-Z0-9-]+)",
            "fecha_ingreso": r"(?:FECHA\s+INGRESO|FECHA\s+DE\s+INGRESO):\s*(\d{2}/\d{2}/\d{4}(?:\s+\d{2}:\d{2}:\d{2})?)",
            "consumidor_nombre": r"Nombres?:\s*([^\n\r\t]+?)\s+(?:Apellidos|Apellido Paterno):",
            "consumidor_apellido": r"(?:Apellidos|Apellido Paterno):\s*([^\n\r\t]+?)\s+(?:Rut|R\.U\.T|CÉDULA):",
            "consumidor_rut": r"(?:Rut|R\.U\.T|CÉDULA):\s*([\d\.-kK]+)",
            "consumidor_direccion": r"Dirección:\s*([^\n\r\t]+)",
            "consumidor_comuna": r"Comuna:\s*([^\n\r\t]+?)\s+Región:",
            "consumidor_region": r"Región:\s*([^\n\r\t]+)",
            "consumidor_telefono": r"Teléfono:\s*([^\n\r\t]+?)\s+(?:Teléfono Celular|Celular):",
            "consumidor_celular": r"(?:Teléfono Celular|Celular):\s*([^\n\r\t]+?)\s+E-mail:",
            "consumidor_email": r"E-mail:\s*([^\n\r\t\s]+)",
            "fecha_hecho": r"Fecha del Hecho:\s*(\d{2}/\d{2}/\d{4}(?:\s+\d{2}:\d{2}:\d{2})?)",
            "boleta_contrato": r"No\.?\s*Boleta y/o Contrato:\s*([^\n\r\t]+)",
            "medio_pago": r"Medio de pago:\s*([^\n\r\t]+)",
            "tramo_precio": r"Tramo de precio:\s*([^\n\r\t]+?)\s+Precio exacto:",
            "tramo_monto_adicional": r"Tramo de monto adicional gastado:\s*([^\n\r\t]+?)\s+Monto exacto:",
            "se_comunico_con_empresa": r"Se ha comunicado con la empresa:\s*([^\n\r\t]+)",
            "respuesta_empresa": r"Respuesta de la empresa:\s*([^\n\r\t]+)",
        }

        for key, pattern in patterns.items():
            match = re.search(pattern, full_text, re.IGNORECASE)
            if match:
                data[key] = match.group(1).strip()
            else:
                data[key] = None

        # Fallback for Case Number if not found by label
        if not data.get("numero_caso"):
            match = re.search(r"\b(R\d+[A-Z]\d+)\b", full_text)
            if match:
                data["numero_caso"] = match.group(1)
            else:
                # Even broader fallback for any R... format
                match = re.search(r"\b(R[0-9]{4}[A-Z][0-9]+)\b", full_text)
                if match:
                    data["numero_caso"] = match.group(1)

        # Special handling for multiline fields
        explicacion_match = re.search(r"Explique a continuación cómo ocurrieron los hechos:\s*(.*?)(?=Solución solicitada 1:|$)", full_text, re.DOTALL | re.IGNORECASE)
        if explicacion_match:
            data["explicacion_hechos"] = explicacion_match.group(1).strip()

        solucion1_match = re.search(r"Solución solicitada 1:\s*(.*?)(?=Solución solicitada 2:|$)", full_text, re.DOTALL | re.IGNORECASE)
        if solucion1_match:
            data["solucion_solicitada_1"] = solucion1_match.group(1).strip()

        solucion2_match = re.search(r"Solución solicitada 2:\s*(.*?)(?=\nwww\.sernac\.cl|$)", full_text, re.DOTALL | re.IGNORECASE)
        if solucion2_match:
            data["solucion_solicitada_2"] = solucion2_match.group(1).strip()

        # Parse dates
        for date_key in ["fecha_ingreso", "fecha_hecho"]:
            if data.get(date_key):
                date_str = data[date_key]
                for fmt in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y"):
                    try:
                        data[date_key] = datetime.strptime(date_str, fmt)
                        break
                    except ValueError:
                        continue

        return data
