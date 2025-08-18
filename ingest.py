import os
import csv
import sqlite3
import datetime
from dateutil import parser
from dotenv import load_dotenv

load_dotenv()
DB_PATH = os.getenv("DB_PATH")

def ingest_csvs():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS grants (id INTEGER PRIMARY KEY, source_csv TEXT, title TEXT, org TEXT, country TEXT, city TEXT, discipline TEXT, subdiscipline TEXT, language TEXT, grant_type TEXT, amount TEXT, currency TEXT, deadline_date TEXT, url TEXT, notes TEXT, UNIQUE(title, org, deadline_date))""")
    for root, _, files in os.walk("data/csvs"):
        for file in files:
            if not file.lower().endswith('.csv'):
                continue
            path = os.path.join(root, file)
            with open(path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    deadline = parser.parse(row.get('deadline_date', ''), dayfirst=True).isoformat() if row.get('deadline_date') else None
                    try:
                        c.execute("INSERT OR IGNORE INTO grants (source_csv, title, org, country, city, discipline, subdiscipline, language, grant_type, amount, currency, deadline_date, url, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                                  (file, row.get('title'), row.get('org'), row.get('country'), row.get('city'), row.get('discipline'), row.get('subdiscipline'), row.get('language'), row.get('grant_type'), row.get('amount'), row.get('currency'), deadline, row.get('url'), row.get('notes')))
                    except sqlite3.IntegrityError:
                        pass  # Idempotente
    conn.commit()
    conn.close()