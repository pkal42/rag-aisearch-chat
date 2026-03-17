"""Create the blob indexer with HTML parsing mode and field mappings."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from azure.identity import DefaultAzureCredential
from azure.search.documents.indexes import SearchIndexerClient
from azure.search.documents.indexes.models import (
    SearchIndexer,
    IndexingParameters,
    IndexingParametersConfiguration,
)

import config

DATASOURCE_NAME = f"{config.SEARCH_INDEX_NAME}-blob-ds"
SKILLSET_NAME = f"{config.SEARCH_INDEX_NAME}-skillset"
INDEXER_NAME = f"{config.SEARCH_INDEX_NAME}-indexer"


def create_indexer() -> None:
    client = SearchIndexerClient(
        endpoint=config.SEARCH_ENDPOINT,
        credential=DefaultAzureCredential(),
    )

    indexer = SearchIndexer(
        name=INDEXER_NAME,
        description="Index HTML blobs with chunking, embeddings, and metadata enrichment",
        data_source_name=DATASOURCE_NAME,
        target_index_name=config.SEARCH_INDEX_NAME,
        skillset_name=SKILLSET_NAME,
        parameters=IndexingParameters(
            configuration=IndexingParametersConfiguration(
                parsing_mode="default",
                query_timeout=None,
            ),
            batch_size=1,
            max_failed_items=-1,
            max_failed_items_per_batch=-1,
        ),
    )

    result = client.create_or_update_indexer(indexer)
    print(f"✅ Indexer '{result.name}' created/updated successfully")
    print("   Run the indexer from the Azure Portal or call client.run_indexer()")


if __name__ == "__main__":
    create_indexer()
