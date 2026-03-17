"""Standalone hybrid query test — validates search works end-to-end."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizableTextQuery

import config


def hybrid_query(
    query_text: str,
    odata_filter: str | None = None,
    top_k: int = 5,
) -> list[dict]:
    client = SearchClient(
        endpoint=config.SEARCH_ENDPOINT,
        index_name=config.SEARCH_INDEX_NAME,
        credential=DefaultAzureCredential(),
    )

    vector_query = VectorizableTextQuery(
        text=query_text,
        k_nearest_neighbors=top_k,
        fields="content_vector",
    )

    results = client.search(
        search_text=query_text,
        vector_queries=[vector_query],
        filter=odata_filter,
        select=["chunk_id", "title", "chunk_text", "chunk_index",
                "Area", "Type", "DateModified", "Jurisdiction", "source_url"],
        top=top_k,
        query_type="semantic",
        semantic_configuration_name="default-semantic",
    )

    hits = []
    for r in results:
        hits.append({
            "chunk_id": r["chunk_id"],
            "title": r["title"],
            "chunk_text": r["chunk_text"],
            "chunk_index": r.get("chunk_index"),
            "Area": r.get("Area"),
            "Type": r.get("Type"),
            "DateModified": r.get("DateModified"),
            "Jurisdiction": r.get("Jurisdiction"),
            "source_url": r.get("source_url"),
            "score": r.get("@search.score"),
        })
    return hits


def main() -> None:
    print("=" * 60)
    print("Hybrid Query Test")
    print("=" * 60)

    # Test 1: Simple query
    print("\n--- Test 1: 'hazmat storage requirements' ---")
    for hit in hybrid_query("hazmat storage requirements"):
        print(f"  [{hit['score']:.4f}] {hit['title']} (chunk {hit['chunk_index']})")
        print(f"    Area={hit['Area']} Type={hit['Type']} Jurisdiction={hit['Jurisdiction']}")
        print(f"    {hit['chunk_text'][:120]}...")

    # Test 2: Query with OData filter
    print("\n--- Test 2: 'safety' with filter Area eq 'Safety' ---")
    for hit in hybrid_query("safety training", odata_filter="Area eq 'Safety'"):
        print(f"  [{hit['score']:.4f}] {hit['title']} (chunk {hit['chunk_index']})")
        print(f"    Area={hit['Area']} Type={hit['Type']} Jurisdiction={hit['Jurisdiction']}")
        print(f"    {hit['chunk_text'][:120]}...")

    # Test 3: Date range filter
    print("\n--- Test 3: 'regulations' from 2023+ ---")
    for hit in hybrid_query(
        "regulations",
        odata_filter="DateModified ge 2023-01-01T00:00:00Z",
    ):
        print(f"  [{hit['score']:.4f}] {hit['title']} (chunk {hit['chunk_index']})")
        print(f"    DateModified={hit['DateModified']}")


if __name__ == "__main__":
    main()
