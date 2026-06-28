import csv
import pandas as pd
from pathlib import Path
import datetime

# Define standard headers for our paper metadata
HEADERS = ["Title", "Year", "Authors", "DOI", "PMID", "Source", "PDF URL", "Status", "Timestamp"]

def init_autosave(directory: Path):
    """Initialize the autosave CSV file."""
    directory.mkdir(parents=True, exist_ok=True)
    autosave_path = directory / "autosave_results.csv"
    
    # Write header if file doesn't exist
    if not autosave_path.exists():
        with open(autosave_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(HEADERS)
            
    return autosave_path

def append_result(filepath: Path, paper_data: dict, status: str):
    """Append a single result to the autosave file to prevent data loss."""
    if not filepath:
        return
        
    try:
        row = [
            paper_data.get("title", ""),
            paper_data.get("year", ""),
            paper_data.get("authors", ""),
            paper_data.get("doi", ""),
            paper_data.get("pmid", ""),
            paper_data.get("source", ""),
            paper_data.get("pdf_url", ""),
            status,
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ]
        
        with open(filepath, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row)
    except Exception as e:
        print(f"Autosave error: {e}")

def export_to_excel(autosave_path: Path, output_dir: Path):
    """Convert the autosave CSV into a formatted Excel file."""
    if not autosave_path or not autosave_path.exists():
        return False, "No data to export (autosave file not found)."
        
    try:
        df = pd.read_csv(autosave_path)
        if df.empty:
            return False, "No data collected yet."
            
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_path = output_dir / f"PaperFlow_Export_{timestamp}.xlsx"
        
        # Write to Excel
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name="Results")
            
            # Simple formatting (auto-adjust column widths)
            worksheet = writer.sheets["Results"]
            for idx, col in enumerate(df.columns, 1):
                worksheet.column_dimensions[worksheet.cell(row=1, column=idx).column_letter].width = 20
                
        return True, str(excel_path)
    except Exception as e:
        return False, str(e)
