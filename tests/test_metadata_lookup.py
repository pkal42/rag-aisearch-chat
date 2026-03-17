"""Unit tests for the Azure Function metadata lookup skill."""

import json
import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime


class TestMetadataLookup(unittest.TestCase):
    """Test the Custom Web API Skill contract and metadata resolution."""

    def _make_request(self, values: list) -> dict:
        """Simulate an HTTP POST to the function with the skill contract."""
        # Import here to allow patching env vars
        import sys
        sys.path.insert(0, "function_app")

        from function_app import metadata_lookup

        req = MagicMock()
        req.get_json.return_value = {"values": values}

        response = metadata_lookup(req)
        return json.loads(response.get_body())

    @patch("function_app._get_table_client")
    def test_successful_lookup(self, mock_table):
        mock_client = MagicMock()
        mock_client.get_entity.return_value = {
            "Area": "Safety",
            "Type": "Regulation",
            "DateModified": datetime(2023, 6, 15),
            "Jurisdiction": "Federal",
        }
        mock_table.return_value = mock_client

        result = self._make_request([
            {
                "recordId": "rec-1",
                "data": {"metadata_storage_name": "hazmat_safety_2023.html"},
            }
        ])

        self.assertEqual(len(result["values"]), 1)
        rec = result["values"][0]
        self.assertEqual(rec["recordId"], "rec-1")
        self.assertEqual(rec["data"]["Area"], "Safety")
        self.assertEqual(rec["data"]["Type"], "Regulation")
        self.assertEqual(rec["data"]["Jurisdiction"], "Federal")
        self.assertIn("2023", rec["data"]["DateModified"])
        self.assertEqual(rec["errors"], [])

    @patch("function_app._get_table_client")
    def test_missing_metadata(self, mock_table):
        mock_client = MagicMock()
        mock_client.get_entity.side_effect = Exception("Entity not found")
        mock_table.return_value = mock_client

        result = self._make_request([
            {
                "recordId": "rec-2",
                "data": {"metadata_storage_name": "unknown.html"},
            }
        ])

        rec = result["values"][0]
        self.assertEqual(rec["recordId"], "rec-2")
        self.assertIsNone(rec["data"]["Area"])
        self.assertTrue(len(rec["warnings"]) > 0)

    @patch("function_app._get_table_client")
    def test_empty_filename(self, mock_table):
        mock_table.return_value = MagicMock()

        result = self._make_request([
            {"recordId": "rec-3", "data": {"metadata_storage_name": ""}},
        ])

        rec = result["values"][0]
        self.assertTrue(len(rec["warnings"]) > 0)
        self.assertIn("No metadata_storage_name", rec["warnings"][0]["message"])

    @patch("function_app._get_table_client")
    def test_recordid_passthrough(self, mock_table):
        mock_client = MagicMock()
        mock_client.get_entity.return_value = {
            "Area": "Environment",
            "Type": "Guideline",
            "DateModified": "2024-01-01",
            "Jurisdiction": "California",
        }
        mock_table.return_value = mock_client

        result = self._make_request([
            {"recordId": "my-unique-id", "data": {"metadata_storage_name": "test.html"}},
        ])

        self.assertEqual(result["values"][0]["recordId"], "my-unique-id")


if __name__ == "__main__":
    unittest.main()
