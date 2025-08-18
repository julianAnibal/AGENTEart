import os
import hashlib
import datetime
import langdetect
import sqlite3
from PIL import Image
import pytesseract
import fitz  # PyMuPDF
from pdf2image import convert_from_path
from dotenv import load_dotenv

load_dotenv()
DB_PATH = os.getenv("DB_PATH", "db/agentegrok.db")

def process_ocr(lang, in_dir):
    try:
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute("""CREATE TABLE IF NOT EXISTS documents (id INTEGER PRIMARY KEY, path TEXT, sha256 TEXT UNIQUE, created_at TEXT, modified_at TEXT, title TEXT, text TEXT, lang TEXT, source TEXT)""")
            c.execute("""CREATE TRIGGER IF NOT EXISTS documents_after_insert AFTER INSERT ON documents BEGIN INSERT INTO docs_fts(rowid, text) VALUES (new.id, new.text); END;""")
            c.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(text, content='documents', content_rowid='id')""")

            for root, _, files in os.walk(in_dir):
                for file in files:
                    path = os.path.join(root, file)
                    if not file.lower().endswith(('.png', '.jpg', '.jpeg', '.tif', '.tiff', '.bmp', '.webp', '.pdf')):
                        continue
                    
                    try:
                        with open(path, "rb") as f:
                            sha = hashlib.sha256(f.read()).hexdigest()
                        
                        if c.execute("SELECT id FROM documents WHERE sha256=?", (sha,)).fetchone():
                            print(f"Skipping already processed file: {path}")
                            continue  # Idempotente
                        
                        text = ""
                        if path.lower().endswith('.pdf'):
                            doc = fitz.open(path)
                            text = "\n".join(page.get_text() for page in doc)
                            if len(text.strip()) < 100:  # Escaso, OCR
                                images = convert_from_path(path)
                                text = "\n".join(pytesseract.image_to_string(img, lang=lang) for img in images)
                        else:
                            text = pytesseract.image_to_string(Image.open(path), lang=lang)
                        
                        detected_lang = langdetect.detect(text) if text.strip() else "unknown"
                        title = file
                        created = datetime.datetime.fromtimestamp(os.path.getctime(path)).isoformat()
                        modified = datetime.datetime.fromtimestamp(os.path.getmtime(path)).isoformat()
                        source = "drive"
                        
                        c.execute("INSERT INTO documents (path, sha256, created_at, modified_at, title, text, lang, source) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                                  (path, sha, created, modified, title, text, detected_lang, source))
                        conn.commit()
                    except Exception as e:
                        print(f"Error processing file {path}: {e}")
    except sqlite3.Error as e:
        print(f"Database error: {e}")

def perform_ocr_on_file(filepath, lang='spa'):
    """
    Performs OCR on a single file (image or PDF) and returns the extracted text.
    """
    text = ""
    try:
        if filepath.lower().endswith(('.pdf')):
            doc = fitz.open(filepath)
            text = "\n".join(page.get_text() for page in doc)
            if len(text.strip()) < 100:  # If text is sparse, try image-based OCR
                images = convert_from_path(filepath)
                text = "\n".join(pytesseract.image_to_string(img, lang=lang) for img in images)
        elif filepath.lower().endswith(('.png', '.jpg', '.jpeg', '.tif', '.tiff', '.bmp', '.webp')):
            text = pytesseract.image_to_string(Image.open(filepath), lang=lang)
        else:
            return "Unsupported file type."
    except Exception as e:
        return f"Error performing OCR on {filepath}: {e}"
    return text