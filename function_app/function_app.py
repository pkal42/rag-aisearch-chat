"""Azure Function v2 — Custom Web API Skill for metadata lookup from Table Storage."""

import json
import logging
import os

import azure.functions as func
from azure.identity import DefaultAzureCredential
from azure.data.tables import TableServiceClient

app = func.FunctionApp()

TABLE_ENDPOINT = os.environ.get("AZURE_TABLE_ENDPOINT", "")
TABLE_NAME = os.environ.get("AZURE_TABLE_NAME", "DocumentMetadata")


def _get_table_client():
    credential = DefaultAzureCredential()
    service = TableServiceClient(endpoint=TABLE_ENDPOINT, credential=credential)
    return service.get_table_client(TABLE_NAME)


@app.route(route="metadata-lookup", methods=["POST"], auth_level=func.AuthLevel.ANONYMOUS)
def metadata_lookup(req: func.HttpRequest) -> func.HttpResponse:
    """Custom Web API Skill endpoint.

    Receives the AI Search skill contract:
    {
      "values": [
        {
          "recordId": "...",
          "data": { "metadata_storage_name": "filename.html" }
        }
      ]
    }

    Returns metadata looked up from Azure Table Storage:
    {
      "values": [
        {
          "recordId": "...",
          "data": { "Area": "...", "Type": "...", "DateModified": "...", "Jurisdiction": "..." },
          "errors": [],
          "warnings": []
        }
      ]
    }
    """
    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse(
            json.dumps({"error": "Invalid JSON"}),
            status_code=400,
            mimetype="application/json",
        )

    values = body.get("values", [])
    results = []
    table_client = _get_table_client()

    for item in values:
        record_id = item.get("recordId", "")
        data = item.get("data", {})
        filename = data.get("metadata_storage_name", "")

        output = {
            "recordId": record_id,
            "data": {
                "Area": None,
                "Type": None,
                "DateModified": None,
                "Jurisdiction": None,
            },
            "errors": [],
            "warnings": [],
        }

        if not filename:
            output["warnings"].append(
                {"message": "No metadata_storage_name provided"}
            )
            results.append(output)
            continue

        try:
            entity = table_client.get_entity(
                partition_key="documents",
                row_key=filename,
            )
            output["data"]["Area"] = entity.get("Area")
            output["data"]["Type"] = entity.get("Type")
            output["data"]["Jurisdiction"] = entity.get("Jurisdiction")

            # DateModified may be a datetime; convert to ISO string
            date_val = entity.get("DateModified")
            if date_val:
                output["data"]["DateModified"] = (
                    date_val.isoformat() if hasattr(date_val, "isoformat") else str(date_val)
                )
        except Exception as e:
            logging.warning(f"Metadata not found for '{filename}': {e}")
            output["warnings"].append(
                {"message": f"No metadata found for '{filename}'"}
            )

        results.append(output)

    return func.HttpResponse(
        json.dumps({"values": results}),
        status_code=200,
        mimetype="application/json",
    )
