# download_dataset.py

import os 
import zipfile
import requests
from io import BytesIO

DATASET_URL = os.getenv("DATASET_URL")
EXTRACT_TO = "dataset"  # Folder where dataset will be extracted

def download_and_extract_zip(url, extract_to):
    os.makedirs(extract_to, exist_ok=True)
    print(f"Downloading from {url}...")
    response = requests.get(url)
    response.raise_for_status()

    print("Extracting ZIP contents...")
    with zipfile.ZipFile(BytesIO(response.content)) as zip_ref:
        zip_ref.extractall(extract_to)

    print(f"✅ Dataset extracted to: {extract_to}")

if __name__ == "__main__":
    download_and_extract_zip(DATASET_URL, EXTRACT_TO)
