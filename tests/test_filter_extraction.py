"""Unit tests for filter extraction and OData filter construction."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from search_client import build_odata_filter


class TestBuildODataFilter(unittest.TestCase):
    """Test OData filter string construction from structured values."""

    def test_single_area_filter(self):
        result = build_odata_filter(area="Safety")
        self.assertEqual(result, "Area eq 'Safety'")

    def test_single_type_filter(self):
        result = build_odata_filter(doc_type="Regulation")
        self.assertEqual(result, "Type eq 'Regulation'")

    def test_single_jurisdiction_filter(self):
        result = build_odata_filter(jurisdiction="California")
        self.assertEqual(result, "Jurisdiction eq 'California'")

    def test_date_from_only(self):
        result = build_odata_filter(date_from="2023-01-01")
        self.assertEqual(result, "DateModified ge 2023-01-01T00:00:00Z")

    def test_date_to_only(self):
        result = build_odata_filter(date_to="2023-12-31")
        self.assertEqual(result, "DateModified le 2023-12-31T23:59:59Z")

    def test_date_range(self):
        result = build_odata_filter(date_from="2023-01-01", date_to="2023-12-31")
        self.assertIn("DateModified ge 2023-01-01T00:00:00Z", result)
        self.assertIn("DateModified le 2023-12-31T23:59:59Z", result)
        self.assertIn(" and ", result)

    def test_combined_filters(self):
        result = build_odata_filter(
            area="Safety",
            doc_type="Regulation",
            jurisdiction="Federal",
            date_from="2023-01-01",
            date_to="2023-12-31",
        )
        self.assertIn("Area eq 'Safety'", result)
        self.assertIn("Type eq 'Regulation'", result)
        self.assertIn("Jurisdiction eq 'Federal'", result)
        self.assertIn("DateModified ge", result)
        self.assertIn("DateModified le", result)
        self.assertEqual(result.count(" and "), 4)

    def test_no_filters_returns_none(self):
        result = build_odata_filter()
        self.assertIsNone(result)

    def test_none_values_ignored(self):
        result = build_odata_filter(area=None, doc_type=None)
        self.assertIsNone(result)

    def test_empty_string_ignored(self):
        result = build_odata_filter(area="", doc_type="")
        self.assertIsNone(result)


class TestFilterExtractionScenarios(unittest.TestCase):
    """Document expected agent filter extraction for key scenarios.

    These are documentation tests — they verify what the agent SHOULD extract.
    Actual agent behavior requires a live LLM.
    """

    def test_scenario_hazmat_2023(self):
        """'hazmat safety docs from 2023' → date filter + query"""
        expected_filter = build_odata_filter(date_from="2023-01-01", date_to="2023-12-31")
        self.assertIn("2023-01-01", expected_filter)
        self.assertIn("2023-12-31", expected_filter)

    def test_scenario_california_env(self):
        """'California environmental guidelines' → jurisdiction filter"""
        expected_filter = build_odata_filter(jurisdiction="California")
        self.assertEqual(expected_filter, "Jurisdiction eq 'California'")

    def test_scenario_safety_regulations(self):
        """'safety regulations' → area + type filter"""
        expected_filter = build_odata_filter(area="Safety", doc_type="Regulation")
        self.assertIn("Area eq 'Safety'", expected_filter)
        self.assertIn("Type eq 'Regulation'", expected_filter)

    def test_scenario_federal_training(self):
        """'federal training materials' → jurisdiction + type filter"""
        expected_filter = build_odata_filter(jurisdiction="Federal", doc_type="Training")
        self.assertIn("Jurisdiction eq 'Federal'", expected_filter)
        self.assertIn("Type eq 'Training'", expected_filter)


if __name__ == "__main__":
    unittest.main()
