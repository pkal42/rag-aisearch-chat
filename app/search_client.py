"""Azure AI Search hybrid query wrapper with citation-ready results."""

import sys
from pathlib import Path

# Allow imports from scripts/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizableTextQuery

import config


# Fields returned for every chunk — used for citations
_SELECT_FIELDS = [
    "chunk_id",
    "title",
    "chunk_text",
    "chunk_index",
    "Area",
    "Type",
    "DateModified",
    "Jurisdiction",
    "source_url",
]


def _build_search_client() -> SearchClient:
    return SearchClient(
        endpoint=config.SEARCH_ENDPOINT,
        index_name=config.SEARCH_INDEX_NAME,
        credential=DefaultAzureCredential(),
    )


def build_odata_filter(
    area: str | None = None,
    doc_type: str | None = None,
    jurisdiction: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> str | None:
    """Build an OData filter string from structured filter values."""
    clauses: list[str] = []

    if area:
        clauses.append(f"Area eq '{area}'")
    if doc_type:
        clauses.append(f"Type eq '{doc_type}'")
    if jurisdiction:
        clauses.append(f"Jurisdiction eq '{jurisdiction}'")
    if date_from:
        clauses.append(f"DateModified ge {date_from}T00:00:00Z")
    if date_to:
        clauses.append(f"DateModified le {date_to}T23:59:59Z")

    return " and ".join(clauses) if clauses else None


def hybrid_search(
    query_text: str,
    odata_filter: str | None = None,
    top_k: int = 5,
) -> list[dict]:
    """Execute a hybrid search (text + vector + optional OData filter).

    Returns a list of dicts, each containing all citation-relevant fields.
    """
    client = _build_search_client()

    vector_query = VectorizableTextQuery(
        text=query_text,
        k_nearest_neighbors=top_k,
        fields="content_vector",
    )

    results = client.search(
        search_text=query_text,
        vector_queries=[vector_query],
        filter=odata_filter,
        select=_SELECT_FIELDS,
        top=top_k,
        query_type="semantic",
        semantic_configuration_name="default-semantic",
    )

    hits = []
    for r in results:
        hits.append({
            "chunk_id": r["chunk_id"],
            "title": r.get("title", ""),
            "chunk_text": r.get("chunk_text", ""),
            "chunk_index": r.get("chunk_index"),
            "Area": r.get("Area"),
            "Type": r.get("Type"),
            "DateModified": str(r.get("DateModified", "")),
            "Jurisdiction": r.get("Jurisdiction"),
            "source_url": r.get("source_url", ""),
            "score": r.get("@search.score"),
        })
    return hits
