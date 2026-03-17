"""Orchestrates the full indexing pipeline setup."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from create_datasource import create_datasource
from create_index import create_index
from create_skillset import create_skillset
from create_indexer import create_indexer
from upload_sample_data import upload_blobs, upload_metadata


def main() -> None:
    print("=" * 60)
    print("RAG HTML Index — Full Pipeline Setup")
    print("=" * 60)

    print("\n📦 Step 1: Upload sample data")
    upload_blobs()
    upload_metadata()

    print("\n🗂️  Step 2: Create data source")
    create_datasource()

    print("\n📋 Step 3: Create index")
    create_index()

    print("\n⚙️  Step 4: Create skillset")
    create_skillset()

    print("\n🔄 Step 5: Create indexer")
    create_indexer()

    print("\n" + "=" * 60)
    print("✅ Pipeline setup complete!")
    print("   The indexer will run automatically on schedule.")
    print("   To run immediately: scripts/run_indexer.py or Azure Portal.")
    print("=" * 60)


if __name__ == "__main__":
    main()
