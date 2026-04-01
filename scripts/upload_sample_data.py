"""Upload sample document blobs (HTML, PDF, DOCX, TXT, MD) and metadata to Azure Storage."""

import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient
from azure.data.tables import TableServiceClient

import config

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"


def upload_blobs() -> None:
    credential = DefaultAzureCredential()
    blob_service = BlobServiceClient(
        account_url=config.STORAGE_ACCOUNT_URL,
        credential=credential,
    )
    container = blob_service.get_container_client(config.BLOB_CONTAINER_NAME)

    # Create container if it doesn't exist
    try:
        container.create_container()
        print(f"  Created container '{config.BLOB_CONTAINER_NAME}'")
    except Exception:
        print(f"  Container '{config.BLOB_CONTAINER_NAME}' already exists")

    format_dirs = {
        "html": "*.html",
        "pdf": "*.pdf",
        "docx": "*.docx",
        "txt": "*.txt",
        "md": "*.md",
    }
    for subdir, pattern in format_dirs.items():
        dir_path = SAMPLE_DIR / subdir
        if not dir_path.exists():
            continue
        for file_path in dir_path.glob(pattern):
            blob_client = container.get_blob_client(file_path.name)
            with open(file_path, "rb") as f:
                blob_client.upload_blob(f, overwrite=True, content_settings=None)
            print(f"  Uploaded blob: {file_path.name}")


def upload_metadata() -> None:
    credential = DefaultAzureCredential()
    table_service = TableServiceClient(
        endpoint=config.TABLE_ENDPOINT,
        credential=credential,
    )

    # Create table if it doesn't exist
    try:
        table_service.create_table(config.TABLE_NAME)
        print(f"  Created table '{config.TABLE_NAME}'")
    except Exception:
        print(f"  Table '{config.TABLE_NAME}' already exists")

    table_client = table_service.get_table_client(config.TABLE_NAME)

    metadata_file = SAMPLE_DIR / "metadata.json"
    with open(metadata_file) as f:
        records = json.load(f)

    for record in records:
        table_client.upsert_entity(record)
        print(f"  Upserted metadata: {record['RowKey']}")


if __name__ == "__main__":
    print("Uploading HTML blobs...")
    upload_blobs()
    print("\nUploading metadata...")
    upload_metadata()
    print("\n✅ Sample data uploaded successfully")
