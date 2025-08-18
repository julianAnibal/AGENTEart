import os
import sqlite3
import csv
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.getenv("DB_PATH", "db/agentegrok.db")
SHEET_URL = os.getenv("SHEET_URL") # Puede ser None si se pasa por argumento
GID = int(os.getenv("SHEET_GID", 0)) # Default GID
GOOGLE_CREDS_PATH = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

def _find_worksheet_by_gid(spreadsheet, gid):
    """Busca una hoja de cálculo por su GID real."""
    for worksheet in spreadsheet.worksheets():
        if worksheet.id == gid:
            return worksheet
    return None

def export_to_sheet(sheet_url, gid, top):
    # Usar un bloque with para asegurar que la conexión a la BD se cierre
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        matches = c.execute("SELECT m.score, g.title, g.org, g.country, g.discipline, g.deadline_date, g.url, m.reasons_json, d.text FROM matches m JOIN grants g ON m.grant_id=g.id LEFT JOIN documents d ON d.id=m.doc_id ORDER BY m.score DESC LIMIT ?", (top,)).fetchall()

    headers = ['rank', 'score', 'title', 'org', 'country', 'discipline', 'deadline_date', 'url', 'reasons', 'doc_samples']
    # Limitar el texto del documento a 200 caracteres para no sobrecargar la hoja
    data = [[i+1] + list(row[:-1]) + [str(row[-1])[:200] if row[-1] else ""] for i, row in enumerate(matches)]

    try:
        if not GOOGLE_CREDS_PATH:
            raise FileNotFoundError("GOOGLE_APPLICATION_CREDENTIALS path not set in .env")

        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_CREDS_PATH, scope)
        client = gspread.authorize(creds)

        # Priorizar los argumentos de la CLI sobre las variables de entorno
        final_sheet_url = sheet_url or SHEET_URL
        if not final_sheet_url:
            raise ValueError("Sheet URL must be provided via CLI argument or SHEET_URL in .env")

        spreadsheet = client.open_by_url(final_sheet_url)
        target_gid = gid if gid is not None else GID

        sheet = _find_worksheet_by_gid(spreadsheet, target_gid)

        if not sheet:
            print(f"Warning: Worksheet with GID {target_gid} not found. Falling back to the first worksheet.")
            sheet = spreadsheet.get_worksheet(0) # Fallback a la primera hoja
        
        if not sheet:
            raise gspread.exceptions.WorksheetNotFound("The spreadsheet contains no worksheets.")

        sheet.clear()
        sheet.append_row(headers)
        sheet.append_rows(data)
        print(f"Successfully exported {len(data)} rows to Google Sheet.")
    except (gspread.exceptions.SpreadsheetNotFound, gspread.exceptions.WorksheetNotFound, FileNotFoundError) as e:
        print(f"Error accessing Google Sheets: {e}. Falling back to CSV.")
        with open("export.csv", 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(data)