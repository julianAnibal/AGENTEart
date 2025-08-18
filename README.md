# AGENTEart
README.md
AGENTEart grok: Pipeline Local de OCR con Base de Conocimiento + Ranking de Convocatorias
MVP para sincronizar insumos de Drive, OCR en imágenes/PDFs, base local con búsqueda, scoring de becas vs perfil, y export a Google Sheets. Ejecutable local en Mac M3 Pro.
Requisitos

Python 3.12.
Tesseract OCR: brew install tesseract tesseract-lang.
Pip install desde requirements.txt: pip install -r requirements.txt.
Copia .env.example a .env y llena variables (e.g., GOOGLE_APPLICATION_CREDENTIALS=path/to/creds.json).
Para API: Crea service account en Google Cloud, descarga JSON, comparte Drive/Sheet con el service email. Guía: https://developers.google.com/workspace/guides/create-credentials.

Setup

git clone repo.
pip install -r requirements.txt.
Descarga manual insumos a data/images/ y data/csvs/ si no usas sync auto (ver abajo).
Edita perfil.yaml con tus datos.

Uso CLI
textpython -m src.cli sync --gdown  # O --api
python -m src.cli ingest
python -m src.cli ocr --in data/images
python -m src.cli rank --perfil perfil.yaml --top 50
python -m src.cli export --sheet "https://docs.google.com/spreadsheets/d/1TkX8mY0Z1pyGGiuO5Si35AEiUY7rBpxhZgA5xB4Qr2g" --gid 0 --top 50
python -m src.cli search "IA arte"
python -m src.cli show 1

Sync Fallback: Si links no públicos, descarga manual de https://drive.google.com/drive/folders/1MQxmhDdJb8CcCHKFMVaunEIR9bgrcy6- (imágenes) y https://drive.google.com/drive/folders/1yoPuKNMXA2stwZcp2aMm_KVeT8A4wc17 (CSVs), coloca en data/.

Notas

Zona horaria: America/Bogota para deadlines.
Scoring: +1 geog si CO/LatAm/global; intersección disc (difflib >0.6); lang match; elig (age/citizen); timing (e^(-((days-26)/19)^2) para 7-45 días, 0 si <72h o vencido).
Licencia: MIT.