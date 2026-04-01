"""RAG Agent using Microsoft Agent Framework with Azure AI Foundry Models.

Uses AzureOpenAIResponsesClient routed through the Foundry project endpoint
and the Agent Framework's @tool decorator for automatic function-calling
orchestration. The agent extracts structured filters from user queries and
returns grounded answers with exact inline citations.
"""

import asyncio
import json
import sys
from pathlib import Path
from typing import Annotated, Any

# Allow imports from scripts/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from pydantic import Field

from agent_framework import Agent, tool
from agent_framework.azure import AzureOpenAIResponsesClient
from azure.identity import DefaultAzureCredential

import config
from search_client import hybrid_search, build_odata_filter

# ── Agent system instructions ──
SYSTEM_INSTRUCTIONS = """You are a document research assistant. You answer user questions by
searching a corpus of indexed documents in multiple formats (HTML, PDF, DOCX, TXT, MD).
Each document has metadata: Area, Type, DateModified, and Jurisdiction.

WHEN THE USER'S QUERY IMPLIES CONSTRAINTS, you MUST call the search_documents function with
the appropriate filter parameters. Examples:
- "hazmat safety docs from 2023" → date_from="2023-01-01", date_to="2023-12-31", query="hazmat safety"
- "California environmental guidelines" → jurisdiction="California", query="environmental guidelines"
- "safety regulations" → area="Safety", doc_type="Regulation", query="safety regulations"

CITATION RULES (MANDATORY):
1. Every factual claim MUST have an inline citation marker placed IMMEDIATELY after the
   specific claim it supports — NOT at the end of the sentence or paragraph. Each fact
   gets its own citation right where it appears.
2. Each citation number maps to a specific search result (document chunk).
3. When citing, QUOTE the exact words from the source — do not paraphrase.
4. NEVER group multiple citations together like [1][2][3]. Spread them across the answer,
   one per claim, at the exact point where that claim appears.

CORRECT example (citations placed inline next to each individual claim):
  Secondary containment must hold "at least 110% of the largest container" [1]. Drivers
  transporting hazardous materials must hold a "valid Hazardous Materials Endorsement (HME)
  certification" [2]. Training records "must be maintained for the duration of employment
  plus 30 years" [1].

WRONG example (citations clustered together):
  Facilities must follow containment, transportation, and training rules [1][2][3].

5. After your answer, list all references in this format:

**References:**
- [1] *{title}* — Area: {Area}, Type: {Type}, Jurisdiction: {Jurisdiction}, Modified: {DateModified}
  > "{exact excerpt from the chunk}"
- [2] ...

If no relevant documents are found, say so clearly. Never fabricate information."""


# ── Tool definition ──

@tool(approval_mode="never_require")
def search_documents(
    query: Annotated[str, Field(description="The semantic search query — the core question without filter constraints.")],
    area: Annotated[str, Field(description="Filter by Area (e.g., 'Safety', 'Environment'). Omit if not specified.")] = "",
    doc_type: Annotated[str, Field(description="Filter by Type (e.g., 'Regulation', 'Guideline', 'Training'). Omit if not specified.")] = "",
    jurisdiction: Annotated[str, Field(description="Filter by Jurisdiction (e.g., 'Federal', 'California'). Omit if not specified.")] = "",
    date_from: Annotated[str, Field(description="Start date filter (YYYY-MM-DD). Omit if not specified.")] = "",
    date_to: Annotated[str, Field(description="End date filter (YYYY-MM-DD). Omit if not specified.")] = "",
    **kwargs: Any,
) -> str:
    """Search the document corpus using hybrid search (semantic + keyword + vector).
    Optionally filter by metadata: Area, Type, Jurisdiction, date range."""
    # Normalise empty strings to None for the filter builder
    area_val = area or None
    doc_type_val = doc_type or None
    jurisdiction_val = jurisdiction or None
    date_from_val = date_from or None
    date_to_val = date_to or None

    odata_filter = build_odata_filter(
        area=area_val,
        doc_type=doc_type_val,
        jurisdiction=jurisdiction_val,
        date_from=date_from_val,
        date_to=date_to_val,
    )

    hits = hybrid_search(query_text=query, odata_filter=odata_filter, top_k=5)

    # Build filters dict for UI display
    filters_applied = {
        k: v for k, v in {
            "area": area_val, "doc_type": doc_type_val,
            "jurisdiction": jurisdiction_val,
            "date_from": date_from_val, "date_to": date_to_val,
        }.items() if v is not None
    }

    # Capture results via runtime kwargs so the caller can access them
    kwargs["_filters_applied"] = filters_applied

    if not hits:
        kwargs["_citations"] = []
        return json.dumps({"results": [], "message": "No documents matched the query and filters."})

    context_blocks = []
    for i, hit in enumerate(hits, 1):
        block = {
            "ref": i,
            "title": hit["title"],
            "Area": hit["Area"],
            "Type": hit["Type"],
            "DateModified": hit["DateModified"],
            "Jurisdiction": hit["Jurisdiction"],
            "chunk_index": hit["chunk_index"],
            "source_url": hit["source_url"],
            "content": hit["chunk_text"],
        }
        context_blocks.append(block)

    kwargs["_citations"] = context_blocks

    return json.dumps({"results": context_blocks}, default=str)


class RAGAgent:
    """Manages a Microsoft Agent Framework agent backed by Foundry Models."""

    def __init__(self):
        self._agent: Agent | None = None

    def initialize(self) -> None:
        """Create the agent with the search function tool."""
        client = AzureOpenAIResponsesClient(
            project_endpoint=config.PROJECT_ENDPOINT,
            deployment_name=config.MODEL_DEPLOYMENT_NAME,
            credential=DefaultAzureCredential(),
        )

        self._agent = Agent(
            client=client,
            name="rag-html-search-agent",
            instructions=SYSTEM_INSTRUCTIONS,
            tools=[search_documents],
        )
        print(f"Agent created: {self._agent.name}")

    def ask(self, user_message: str) -> dict:
        """Send a user message, return structured response.

        Returns:
            {
                "answer": str,
                "filters_applied": dict,
                "citations": list,
            }
        """
        if not self._agent:
            self.initialize()

        # Shared state dict — the tool writes filters/citations here
        shared_state: dict[str, Any] = {}

        response = asyncio.run(
            self._agent.run(
                user_message,
                function_invocation_kwargs=shared_state,
            )
        )

        return {
            "answer": response.text or "",
            "filters_applied": shared_state.get("_filters_applied", {}),
            "citations": shared_state.get("_citations", []),
        }

    def cleanup(self) -> None:
        """No remote resources to clean up with Agent Framework."""
        pass

    def __enter__(self):
        self.initialize()
        return self

    def __exit__(self, *args):
        self.cleanup()
