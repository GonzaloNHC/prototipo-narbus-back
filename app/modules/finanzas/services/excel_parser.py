import pandas as pd
import io
from datetime import datetime
import re
from typing import List, Dict, Any

class FinanzasExcelParser:
    @staticmethod
    def parse(file_content: bytes, filename: str) -> List[Dict[str, Any]]:
        """
        Detecta si es Excel real o HTML (Defontana) y procesa el Informe por Análisis.
        """
        results = []
        
        try:
            # Detectar si es un archivo HTML (Defontana lo exporta con extensión .xls)
            is_html = False
            try:
                first_bytes = file_content[:150].lower()
                if b'<html>' in first_bytes or b'<html' in first_bytes or b'<!doctype html' in first_bytes:
                    is_html = True
            except Exception:
                pass

            if is_html:
                # Leer tablas HTML (pd.read_html retorna una lista de DataFrames)
                tables = pd.read_html(io.BytesIO(file_content))
                if len(tables) >= 2:
                    t0, t1 = tables[0], tables[1]
                    # Rellenar t0 con columnas nulas para que coincida en columnas con t1 y concatenarlos
                    cols_needed = t1.shape[1] - t0.shape[1]
                    if cols_needed > 0:
                        for i in range(cols_needed):
                            t0[f"empty_{i}"] = None
                    t0.columns = t1.columns
                    combined_df = pd.concat([t0, t1], ignore_index=True)
                    
                    # Extraer metadatos generales del informe
                    metadata = FinanzasExcelParser._extract_metadata(combined_df, filename)
                    metadata['sheet_name'] = "HTML_Report"
                    
                    # Procesar el contenido
                    sheet_results = FinanzasExcelParser._process_informe_analisis(combined_df, metadata)
                    results.extend(sheet_results)
                else:
                    raise ValueError("El archivo HTML no contiene el formato esperado (se requieren al menos 2 tablas).")
            else:
                # Leer el Excel (sin cabecera para procesar metadatos), todas las hojas
                dfs = pd.read_excel(io.BytesIO(file_content), header=None, sheet_name=None)
                
                for sheet_name, df in dfs.items():
                    if df.empty:
                        continue
                    
                    # Extraer metadatos generales del informe
                    metadata = FinanzasExcelParser._extract_metadata(df, filename)
                    metadata['sheet_name'] = str(sheet_name)
                    
                    # Procesar el contenido
                    sheet_results = FinanzasExcelParser._process_informe_analisis(df, metadata)
                    results.extend(sheet_results)
            
        except Exception as e:
            print(f"Error parseando archivo {filename}: {str(e)}")
            raise ValueError(f"Error en formato de archivo: {str(e)}")
        
        return results

    @staticmethod
    def _extract_metadata(df: pd.DataFrame, filename: str) -> Dict[str, Any]:
        """
        Extrae empresa, fechas y periodos del encabezado y nombre de archivo.
        """
        metadata = {
            'empresa_nombre': None,
            'empresa_rut': None,
            'fecha_informe': None,
            'periodo_inicio': None,
            'periodo_fin': None,
            'mes': None,
            'anio': None,
            'archivo_origen': filename
        }

        # 1. Info del Header (Solo primeras 8 filas para evitar datos de tabla)
        rows = df.head(8).values.tolist()
        for i, row in enumerate(rows):
            row_str = " ".join([str(x) for x in row if pd.notna(x)])
            
            # RUT (Buscamos el primero que aparezca en el header)
            rut_match = re.search(r'(\d{1,2}\.?\d{3}\.?\d{3}-[\dkK])', row_str)
            if rut_match and not metadata['empresa_rut']:
                metadata['empresa_rut'] = rut_match.group(1).replace('.', '')
                
                # El nombre suele estar en la fila 0 o en la misma fila del RUT celda 0
                if i == 0:
                    metadata['empresa_nombre'] = str(row[0])
                elif not metadata['empresa_nombre']:
                    metadata['empresa_nombre'] = str(row[0])

            # Fecha Informe (Ej: Fecha :14/11/2025)
            fecha_match = re.search(r'Fecha\s*:?\s*(\d{2}/\d{2}/\d{4})', row_str)
            if fecha_match and not metadata['fecha_informe']:
                metadata['fecha_informe'] = datetime.strptime(fecha_match.group(1), '%d/%m/%Y').date()
        
        # Si el nombre extraído es igual al RUT o coincide con números/guión, usamos la fila 0 celda 0
        if (not metadata['empresa_nombre'] or metadata['empresa_nombre'] == metadata['empresa_rut'] or re.match(r'^[\d\-kK.]+$', str(metadata['empresa_nombre']))) and len(rows) > 0:
            first_cell = rows[0][0]
            if pd.notna(first_cell) and str(first_cell).strip():
                metadata['empresa_nombre'] = str(first_cell).strip()

        # 2. Info del Nombre de Archivo (Periodos)
        # Formato: ...-01-04-2026-30-04-2026-...
        date_matches = re.findall(r'(\d{2}-\d{2}-\d{4})', filename)
        if len(date_matches) >= 2:
            metadata['periodo_inicio'] = datetime.strptime(date_matches[0], '%d-%m-%Y').date()
            metadata['periodo_fin'] = datetime.strptime(date_matches[1], '%d-%m-%Y').date()
            metadata['mes'] = metadata['periodo_inicio'].month
            metadata['anio'] = metadata['periodo_inicio'].year

        # 3. Extraer periodos del contenido (HTML) si no están en el nombre de archivo
        if not metadata['periodo_inicio'] or not metadata['periodo_fin']:
            for row in rows:
                row_str = " ".join([str(x) for x in row if pd.notna(x)])
                # Buscar fechas con formato DD/MM/AAAA o DD-MM-AAAA
                dates = re.findall(r'(\d{2}/\d{2}/\d{4}|\d{2}-\d{2}-\d{4})', row_str)
                if len(dates) >= 2:
                    try:
                        fmt0 = '%d/%m/%Y' if '/' in dates[0] else '%d-%m-%Y'
                        fmt1 = '%d/%m/%Y' if '/' in dates[1] else '%d-%m-%Y'
                        metadata['periodo_inicio'] = datetime.strptime(dates[0], fmt0).date()
                        metadata['periodo_fin'] = datetime.strptime(dates[1], fmt1).date()
                        metadata['mes'] = metadata['periodo_inicio'].month
                        metadata['anio'] = metadata['periodo_inicio'].year
                        break
                    except Exception:
                        pass

        return metadata

    @staticmethod
    def _process_informe_analisis(df: pd.DataFrame, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        movements = []
        rows = df.values.tolist()
        
        col_map = {}
        data_start_row = -1
        
        # 1. Encontrar Cabecera
        for i, row in enumerate(rows):
            row_str = " ".join([str(x) for x in row if pd.notna(x)]).lower()
            if ('cuenta' in row_str or 'fecha' in row_str) and ('cargo' in row_str or 'débito' in row_str or 'debito' in row_str):
                data_start_row = i + 1
                for idx, val in enumerate(row):
                    if pd.isna(val): continue
                    v = str(val).lower()
                    if 'cuenta' in v: col_map['cuenta'] = idx
                    elif 'descripción' in v or 'descripcion' in v: col_map['descripcion'] = idx
                    elif ('fecha' in v or 'fec' in v) and 'venci' not in v:
                        is_doc_date = any(x in v for x in ['doc', 'pago', 'emis'])
                        if 'fecha' not in col_map:
                            col_map['fecha'] = idx
                            col_map['_fecha_is_doc'] = is_doc_date
                        else:
                            prev_is_doc = col_map.get('_fecha_is_doc', False)
                            if is_doc_date and not prev_is_doc:
                                col_map['fecha'] = idx
                                col_map['_fecha_is_doc'] = True
                    elif 'tipo mov.' in v: col_map['tipo_mov'] = idx          # debe ir ANTES de 'tipo'
                    elif 'tipo' in v and 'mov' not in v: col_map['tipo'] = idx # solo la col. 'Tipo'
                    elif 'número' in v and 'doc' not in v: col_map['numero'] = idx
                    elif 'numero' in v and 'doc' not in v: col_map['numero'] = idx
                    elif 'id ficha' in v: col_map['id_ficha'] = idx
                    elif 'ficha' in v and 'id' not in v: col_map['ficha'] = idx
                    elif 'cargo' in v or 'débito' in v or 'debito' in v: col_map['cargo'] = idx
                    elif 'abono' in v or 'crédito' in v or 'credito' in v: col_map['abono'] = idx
                    elif 'saldo' in v: col_map['saldo'] = idx
                    elif 'código doc.' in v: col_map['codigo_doc'] = idx
                    elif 'documento' in v: col_map['documento'] = idx
                    elif 'vencimiento' in v: col_map['vencimiento'] = idx
                    elif 'número doc.' in v: col_map['numero_doc'] = idx
                    elif 'serie' in v and 'pago' not in v: col_map['serie'] = idx
                    elif 'número mov.' in v: col_map['numero_mov'] = idx
                    elif 'moneda ref.' in v: col_map['moneda_ref'] = idx
                    elif 'comentario' in v: col_map['comentario'] = idx
                    elif 'doc. pago' in v and 'código' not in v and 'número' not in v and 'serie' not in v: col_map['doc_pago'] = idx
                    elif 'código doc. pago' in v: col_map['codigo_doc_pago'] = idx
                    elif 'número doc. pago' in v: col_map['numero_doc_pago'] = idx
                    elif 'serie doc. pago' in v: col_map['serie_doc_pago'] = idx
                col_map.pop('_fecha_is_doc', None)
                break

        if data_start_row == -1:
            return []

        # 2. Procesar Datos
        for i in range(data_start_row, len(rows)):
            row = rows[i]
            
            # Validar si es una fila de datos (debe tener cuenta o fecha)
            if pd.isna(row[col_map.get('cuenta', 0)]) and pd.isna(row[col_map.get('fecha', 0)]):
                continue
            
            # Saltar filas de totales
            if 'total' in str(row).lower():
                continue

            try:
                def clean_num(val):
                    if pd.isna(val): return 0
                    if isinstance(val, (int, float)): return float(val)
                    s = str(val).replace('.', '').replace(',', '.')
                    try: return float(s)
                    except: return 0

                def parse_date(val):
                    if pd.isna(val): return None
                    if isinstance(val, datetime): return val.date()
                    s = str(val).split()[0]
                    for fmt in ('%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y'):
                        try: return datetime.strptime(s, fmt).date()
                        except: continue
                    return None

                mov = {**metadata} # Clonar metadatos
                
                # Mapear columnas dinámicamente
                for key, idx in col_map.items():
                    val = row[idx]
                    if key in ['fecha', 'vencimiento']:
                        mov[key] = parse_date(val)
                    elif key in ['cargo', 'abono', 'saldo']:
                        mov[key] = clean_num(val)
                    elif key in ['numero', 'numero_doc']:
                        try: mov[key] = int(float(str(val).replace('\xa0', ''))) if pd.notna(val) else None
                        except: mov[key] = None
                    else:
                        mov[key] = str(val) if pd.notna(val) else None
                
                # Aplicar clasificación por nombre de hoja si no se detectó por cuenta o si el usuario lo forzó
                sheet_lower = str(metadata.get('sheet_name', '')).lower()
                is_custom_sheet = any(x in sheet_lower for x in ['caja', 'fondo', 'rendir', 'banco'])
                
                if is_custom_sheet:
                    if not mov.get('cuenta'):
                        mov['cuenta'] = metadata['sheet_name']
                    
                    # Asegurar que la descripción contenga la palabra clave para que los filtros del repositorio la atrapen
                    desc = mov.get('descripcion', '') or ''
                    mov['descripcion'] = f"{desc} [{metadata['sheet_name']}]".strip()
                

                # --- FILTRO: solo guardar EGRESOS ---
                tipo_val = str(mov.get('tipo') or mov.get('tipo_mov') or '').strip().upper()
                if tipo_val != 'EGRESO':
                    continue  # Saltar Cpra_FCA, Cpra_FCE, VALE GAS, etc.

                movements.append(mov)
            except Exception as e:
                print(f"Error fila {i}: {str(e)}")
                continue
                
        return movements
