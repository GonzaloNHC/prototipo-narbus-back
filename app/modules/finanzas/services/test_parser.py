import sys
import os
import pandas as pd
import io

# Add the app directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..')))

from app.modules.finanzas.services.excel_parser import FinanzasExcelParser

def test_parser(file_path):
    print(f"Testing file: {file_path}")
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return

    with open(file_path, 'rb') as f:
        content = f.read()
    
    try:
        parser = FinanzasExcelParser()
        results = parser.parse(content, os.path.basename(file_path))
        print(f"Successfully parsed {len(results)} movements.")
        if results:
            print("First movement sample:")
            print(results[0])
        else:
            print("No movements found.")
            # Let's see why
            df = pd.read_excel(io.BytesIO(content), header=None)
            print("First 10 rows of the dataframe:")
            print(df.head(10))
            
            # Check headers
            found_header = False
            for i, row in enumerate(df.values.tolist()):
                row_str = " ".join([str(x) for x in row if pd.notna(x)]).lower()
                if 'cuenta' in row_str and 'ficha' in row_str and 'cargo' in row_str:
                    print(f"Found header at row {i}")
                    found_header = True
                    break
            if not found_header:
                print("Could not find header matching 'cuenta', 'ficha', and 'cargo'")
                # Show one row that might be the header
                for i, row in enumerate(df.values.tolist()):
                    if i > 20: break
                    row_str = " ".join([str(x) for x in row if pd.notna(x)]).lower()
                    if 'fecha' in row_str and 'cargo' in row_str:
                        print(f"Potential header at row {i}: {row_str}")

    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
    files = [
        os.path.join(base_dir, "Informe por analisis TRANSTARGO Y SERVICIOS LIMITADA  14052026.xlsx"),
        os.path.join(base_dir, "Informe-por-analisis-COMPANIA-DE-TRANSPORTES-IGILLAIMA-INTERNACIONAL-S-A-01-04-2026-30-04-2026-1778789282206.xlsx")
    ]
    for f in files:
        test_parser(f)
        print("-" * 50)
