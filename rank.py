import sqlite3
import yaml
import json
import datetime
import os
from dateutil import parser, tz
from dateutil.relativedelta import relativedelta
from difflib import SequenceMatcher
from math import exp
from dotenv import load_dotenv

load_dotenv()
DB_PATH = os.getenv("DB_PATH")
TZ = tz.gettz("America/Bogota")

def rank_grants(perfil_path, top):
    with open(perfil_path, 'r') as f:
        perfil = yaml.safe_load(f)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS matches (doc_id INTEGER, grant_id INTEGER PRIMARY KEY, score REAL, reasons_json TEXT, created_at TEXT)""")
    grants = c.execute("SELECT * FROM grants").fetchall()
    now = datetime.datetime.now(TZ)
    for grant in grants:
        g_id = grant[0]
        reasons = {}
        score = 0.0

        # Geografía
        geo_score = 1 if grant[4] == 'CO' or grant[4] in ['LatAm', 'global'] else 0.5 if grant[4] else 0
        reasons['geography'] = geo_score
        score += geo_score * perfil['weights']['geography']

        # Disciplina
        disc_inter = max(SequenceMatcher(None, d.lower(), grant[6].lower()).ratio() for d in perfil['disciplines']) if grant[6] else 0
        disc_score = disc_inter if disc_inter > 0.6 else 0
        reasons['discipline'] = disc_score
        score += disc_score * perfil['weights']['discipline']

        # Idioma
        lang_score = 1 if grant[8] in perfil['languages'] else 0
        reasons['language'] = lang_score
        score += lang_score * perfil['weights']['language']

        # Eligibilidad
        elig_score = 1  # Asume cumple; hard check edad/nac si data
        if 'age' in grant and int(grant['age']) > perfil['eligibility']['age']:
            elig_score = 0
        reasons['eligibility'] = elig_score
        score += elig_score * perfil['weights']['eligibility']

        # Timing
        if grant[12]:
            deadline = parser.isoparse(grant[12]).astimezone(TZ)
            days = (deadline - now).days
            if days < 3 or days < 0:
                timing_score = 0
            else:
                timing_score = exp(-((days - 26)/19)**2)  # Pico en 26 días (media 7-45)
        else:
            timing_score = 0
        reasons['timing'] = timing_score
        score += timing_score * perfil['weights']['timing']

        created = now.isoformat()
        c.execute("INSERT OR REPLACE INTO matches (grant_id, score, reasons_json, created_at) VALUES (?, ?, ?, ?)",
                  (g_id, score, json.dumps(reasons), created))
    conn.commit()
    conn.close()
    # Top se usa en export