"""Register Azure Blob Storage as a data source for the indexer."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from azure.identity import DefaultAzureCredential
from azure.search.documents.indexes import SearchIndexerClient
from azure.search.documents.indexes.models import (
    SearchIndexerDataContainer,
    SearchIndexerDataSourceConnection,
)

import config

DATASOURCE_NAME = f"{config.SEARCH_INDEX_NAME}-blob-ds"


def create_datasource() -> None:
    client = SearchIndexerClient(
        endpoint=config.SEARCH_ENDPOINT,
        credential=DefaultAzureCredential(),
    )

    data_source = SearchIndexerDataSourceConnection(
        name=DATASOURCE_NAME,
        type="azureblob",
        connection_string=f"ResourceId={config.STORAGE_RESOURCE_ID};",
        container=SearchIndexerDataContainer(name=config.BLOB_CONTAINER_NAME),
    )

    result = client.create_or_update_data_source_connection(data_source)
    print(f"✅ Data source '{result.name}' created/updated successfully")


if __name__ == "__main__":
    create_datasource()
