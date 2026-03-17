"""Integration tests — POC acceptance criteria validation.

These tests require live Azure resources. Set environment variables before running.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexerClient

import config
from search_client import hybrid_search, build_odata_filter


class TestAcceptanceCriteria(unittest.TestCase):
    """End-to-end acceptance tests against live Azure resources."""

    @classmethod
    def setUpClass(cls):
        credential = DefaultAzureCredential()
        cls.search_client = SearchClient(
            endpoint=config.SEARCH_ENDPOINT,
            index_name=config.SEARCH_INDEX_NAME,
            credential=credential,
        )
        cls.indexer_client = SearchIndexerClient(
            endpoint=config.SEARCH_ENDPOINT,
            credential=credential,
        )

    def test_01_indexer_status_success(self):
        """Indexer ran without failures."""
        indexer_name = f"{config.SEARCH_INDEX_NAME}-indexer"
        status = self.indexer_client.get_indexer_status(indexer_name)
        last_result = status.last_result
        self.assertIsNotNone(last_result, "Indexer has not run yet")
        self.assertEqual(last_result.status, "success", f"Indexer failed: {last_result.errors}")
        self.assertEqual(last_result.failed_item_count, 0)

    def test_02_documents_indexed_with_chunks(self):
        """HTML documents are indexed and produce multiple chunks."""
        results = list(self.search_client.search(
            search_text="*",
            select=["chunk_id", "parent_id"],
            top=100,
        ))
        self.assertGreater(len(results), 3, "Expected multiple chunks from indexed documents")

        parent_ids = set(r["parent_id"] for r in results if r.get("parent_id"))
        self.assertGreaterEqual(len(parent_ids), 2, "Expected chunks from at least 2 parent documents")

    def test_03_metadata_populated(self):
        """Metadata fields are populated on indexed chunks."""
        results = list(self.search_client.search(
            search_text="*",
            select=["chunk_id", "Area", "Type", "DateModified", "Jurisdiction"],
            top=10,
        ))

        for r in results:
            self.assertIsNotNone(r.get("Area"), f"Area is null for chunk {r['chunk_id']}")
            self.assertIsNotNone(r.get("Type"), f"Type is null for chunk {r['chunk_id']}")
            self.assertIsNotNone(r.get("DateModified"), f"DateModified is null for chunk {r['chunk_id']}")
            self.assertIsNotNone(r.get("Jurisdiction"), f"Jurisdiction is null for chunk {r['chunk_id']}")

    def test_04_vector_field_populated(self):
        """content_vector is non-null on all chunks."""
        results = list(self.search_client.search(
            search_text="*",
            select=["chunk_id", "content_vector"],
            top=10,
        ))

        for r in results:
            self.assertIsNotNone(r.get("content_vector"), f"Vector is null for chunk {r['chunk_id']}")
            self.assertGreater(len(r["content_vector"]), 0)

    def test_05_hybrid_query_with_filter(self):
        """Hybrid search with OData filter returns scoped results."""
        odata_filter = build_odata_filter(area="Safety")
        results = hybrid_search("hazmat storage requirements", odata_filter=odata_filter)

        self.assertGreater(len(results), 0, "No results returned")
        for r in results:
            self.assertEqual(r["Area"], "Safety", f"Filter violated: Area={r['Area']}")

    def test_06_date_filter_scoping(self):
        """Date range filter excludes documents outside the range."""
        odata_filter = build_odata_filter(date_from="2023-01-01", date_to="2023-12-31")
        results = hybrid_search("safety", odata_filter=odata_filter)

        for r in results:
            self.assertIn("2023", r["DateModified"], f"Date filter violated: {r['DateModified']}")

    def test_07_jurisdiction_filter(self):
        """Jurisdiction filter returns only matching documents."""
        odata_filter = build_odata_filter(jurisdiction="California")
        results = hybrid_search("environmental compliance", odata_filter=odata_filter)

        self.assertGreater(len(results), 0)
        for r in results:
            self.assertEqual(r["Jurisdiction"], "California")

    def test_08_citation_fields_present(self):
        """All citation-relevant fields are present in search results."""
        results = hybrid_search("safety requirements")
        self.assertGreater(len(results), 0)

        required_fields = ["title", "chunk_text", "chunk_index", "source_url",
                           "Area", "Type", "DateModified", "Jurisdiction"]
        for r in results:
            for field in required_fields:
                self.assertIn(field, r, f"Missing citation field: {field}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
