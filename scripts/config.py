"""Shared configuration — loads .env and exposes all settings."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_env_path)


def _get(name: str, default: str = "") -> str:
    return os.getenv(name, default)


# ── Azure AI Foundry ──
PROJECT_ENDPOINT = _get("AZURE_AI_PROJECT_ENDPOINT")
AI_SEARCH_CONNECTION_NAME = _get("AI_SEARCH_CONNECTION_NAME")
MODEL_DEPLOYMENT_NAME = _get("AZURE_AI_MODEL_DEPLOYMENT_NAME", "gpt-4.1-mini")
FOUNDRY_ENDPOINT = _get("AZURE_FOUNDRY_ENDPOINT")  # AI Services account endpoint (for embedding skill)
EMBEDDING_DEPLOYMENT = _get("AZURE_EMBEDDING_DEPLOYMENT_NAME", "text-embedding-3-large")

# ── Azure AI Search (indexing pipeline) ──
SEARCH_ENDPOINT = _get("AZURE_SEARCH_ENDPOINT")
SEARCH_INDEX_NAME = _get("AZURE_SEARCH_INDEX_NAME", "rag-html-index")

# ── Azure Storage ──
STORAGE_ACCOUNT_URL = _get("AZURE_STORAGE_ACCOUNT_URL")  # https://<name>.blob.core.windows.net
STORAGE_RESOURCE_ID = _get("AZURE_STORAGE_RESOURCE_ID")  # /subscriptions/.../storageAccounts/<name>
TABLE_ENDPOINT = _get("AZURE_TABLE_ENDPOINT")            # https://<name>.table.core.windows.net
BLOB_CONTAINER_NAME = _get("AZURE_BLOB_CONTAINER_NAME", "html-documents")
TABLE_NAME = _get("AZURE_TABLE_NAME", "DocumentMetadata")

# ── Azure Function ──
FUNCTION_URL = _get("AZURE_FUNCTION_URL")

# ── Embedding dimensions ──
EMBEDDING_DIMENSIONS = 3072


def validate_required(*names: str) -> None:
    """Validate that all named config values are set. Call at runtime entry points."""
    missing = [n for n in names if not globals().get(n)]
    if missing:
        raise EnvironmentError(
            f"Missing required configuration: {', '.join(missing)}. "
            f"Set the corresponding environment variables in .env"
        )
