import os
import gdown
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
import io
from google.oauth2 import service_account
from tqdm import tqdm
from dotenv import load_dotenv

load_dotenv()

def sync_drive(use_gdown, use_api):
    img_folder_id = "1MQxmhDdJb8CcCHKFMVaunEIR9bgrcy6-"
    csv_folder_id = "1yoPuKNMXA2stwZcp2aMm_KVeT8A4wc17"
    os.makedirs("data/images", exist_ok=True)
    os.makedirs("data/csvs", exist_ok=True)

    if use_gdown:
        gdown.download_folder(f"https://drive.google.com/drive/folders/{img_folder_id}", output="data/images")
        gdown.download_folder(f"https://drive.google.com/drive/folders/{csv_folder_id}", output="data/csvs")
    elif use_api:
        creds = service_account.Credentials.from_service_account_file(os.getenv("GOOGLE_APPLICATION_CREDENTIALS"), scopes=["https://www.googleapis.com/auth/drive"])
        service = build("drive", "v3", credentials=creds)
        for folder_id, out_dir in [(img_folder_id, "data/images"), (csv_folder_id, "data/csvs")]:
            results = service.files().list(q=f"'{folder_id}' in parents").execute()
            files_to_download = results.get("files", [])
            print(f"Syncing files to {out_dir}...")
            for file in tqdm(files_to_download, desc=f"Downloading to {out_dir}"):
                file_path = os.path.join(out_dir, file["name"])
                if os.path.exists(file_path):
                    # tqdm.write(f"Skipping existing file: {file_path}") # Opcional: notificar saltos
                    continue
                request = service.files().get_media(fileId=file["id"])
                fh = io.BytesIO()
                downloader = MediaIoBaseDownload(fh, request)
                done = False
                while not done:
                    status, done = downloader.next_chunk()
                with open(file_path, "wb") as f:
                    f.write(fh.getvalue())
    else:
        print("Ejecuta manual: descarga folders y coloca en data/")