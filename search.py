import sqlite3
import os
from dotenv import load_dotenv

load_dotenv()
DB_PATH = os.getenv("DB_PATH")

def search_db(query):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    results = c.execute("SELECT id, snippet(docs_fts) FROM docs_fts WHERE text MATCH ? ORDER BY rank", (query,)).fetchall()
    conn.close()
    return results

def show_doc(doc_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    result = c.execute("SELECT text FROM documents WHERE id=?", (doc_id,)).fetchone()
    conn.close()
    return result[0] if result else "No encontrado"