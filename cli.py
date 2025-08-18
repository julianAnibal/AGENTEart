import typer
from sync_drive import sync_drive
from ingest import ingest_csvs
from ocr import process_ocr
from rank import rank_grants
from export import export_to_sheet
from search import search_db, show_doc

app = typer.Typer()

@app.command()
def sync(gdown: bool = False, api: bool = False):
    sync_drive(gdown, api)

@app.command()
def ingest():
    ingest_csvs()

@app.command()
def ocr(lang: str = "spa+eng", in_dir: str = "data/images"):
    process_ocr(lang, in_dir)

@app.command()
def rank(perfil: str = "perfil.yaml", top: int = 50):
    rank_grants(perfil, top)

@app.command()
def export(sheet: str = "", gid: int = 0, top: int = 50):
    export_to_sheet(sheet, gid, top)

@app.command()
def search(query: str):
    results = search_db(query)
    for res in results:
        print(res)

@app.command()
def show(doc_id: int):
    print(show_doc(doc_id))

if __name__ == "__main__":
    app()