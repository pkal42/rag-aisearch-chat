# RAG HTML Search — Microsoft Agent Framework + Azure AI Foundry + AI Search

A proof-of-concept for **Retrieval-Augmented Generation (RAG)** over large HTML documents
with structured metadata filtering, powered by the **Microsoft Agent Framework**,
**Azure AI Foundry Models**, and **Azure AI Search**.

Deploys with a single command using the **Azure Developer CLI (`azd`)**.

## Architecture

```
Blob Storage (HTML files)
        ↓
  Indexer + Skillset
    ├─ HTML stripping → text extraction
    ├─ Text split skill (2000 char chunks, 500 overlap)
    ├─ Embedding skill (text-embedding-3-large, 3072 dims)
    ├─ Custom Web API Skill (Azure Function — Flex Consumption)
    │     └─ Lookups metadata from Azure Table Storage
    ↓
  Single Unified Index
    ├─ chunk_text + content_vector (semantic search)
    ├─ Area, Type, DateModified, Jurisdiction (OData filters)
    └─ title, source_url, chunk_index (citations)
        ↓
  Microsoft Agent Framework Agent
    ├─ AzureOpenAIResponsesClient routed via Foundry project endpoint
    ├─ gpt-4.1-mini model with @tool function calling
    ├─ Extracts structured filters from natural language
    ├─ Executes hybrid search (vector + text + OData filters)
    └─ Returns grounded answers with exact inline citations
        ↓
  Streamlit Chat App
```

## Quick Start

### Prerequisites

- Python 3.11+
- [Azure Developer CLI (`azd`)](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd)
- Azure CLI (`az login` for authentication)
- Azure subscription

### 1. Clone and install

```bash
git clone <repo-url>
cd rag-aisearch-chat
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

### 2. Deploy infrastructure and function app

The project uses `azd` to provision all Azure resources and deploy the function app in one step:

```bash
azd auth login
azd init              # select your environment name + region
azd up                # provisions infra + deploys function app
```

This creates the following resources in a resource group named `rg-<env-name>`:

| Resource | Type |
|---|---|
| `<name>-foundry` | AI Services account (Foundry-enabled, `allowProjectManagement`) |
| `<name>-foundry/<name>-project` | AI Foundry project |
| `text-embedding-3-large` | Embedding model deployment (GlobalStandard) |
| `gpt-4.1-mini` | Chat model deployment (GlobalStandard) |
| `<name>-search` | Azure AI Search (Standard, semantic search) |
| `<name>stg` | Storage account (Blob + Table) |
| `<name>-func` | Function App (Flex Consumption, Python 3.11) |

> **Already have resources?** You can deploy just the function app code with `azd deploy`.

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env with your actual resource values (see Environment Variables below)
```

### 4. Run the indexing pipeline

```bash
python scripts/run_all.py
```

This will:
1. Upload sample HTML documents to Blob Storage
2. Upload metadata to Table Storage
3. Create the search index, data source, skillset, and indexer
4. The indexer runs automatically and indexes all documents

### 5. Verify with a test query

```bash
python scripts/query.py
```

### 6. Launch the Streamlit app

```bash
streamlit run app/main.py
```

## Deploying Changes

After modifying the function app code or infrastructure:

```bash
# Deploy only function app code
azd deploy

# Provision infra changes + deploy code
azd up

# Preview infra changes without deploying
azd provision --preview
```

## Example Queries

| User Query | Agent Behavior |
|---|---|
| "What are the hazmat storage requirements?" | Semantic search, no filters |
| "Show me California environmental guidelines" | Jurisdiction=California filter + semantic |
| "Safety regulations from 2023" | Area=Safety, Type=Regulation, DateModified range filter |
| "OSHA PPE training requirements" | Semantic search on training content |
| "Federal hazmat transport rules" | Jurisdiction=Federal filter + semantic |

## How Citations Work

Every answer includes **exact inline citations** traced back to source documents:

1. The agent calls `search_documents()` with extracted filters
2. Search returns chunks with full metadata (title, source_url, chunk_index)
3. The agent's system prompt mandates:
   - Inline `[1]`, `[2]` markers for every claim
   - Exact quotes from source chunks
4. The Streamlit UI renders:
   - Citation cards with document title, excerpt, metadata
   - Expandable reference section with source links

## Project Structure

```
├── azure.yaml                 # Azure Developer CLI service definitions
├── infra/                     # Bicep IaC templates (subscription-scoped)
│   ├── main.bicep             # Orchestrator (creates resource group + all modules)
│   ├── main.parameters.json   # Parameters for azd (uses azd env vars)
│   └── modules/
│       ├── foundry.bicep      # AI Services (Foundry) + project + model deployments
│       ├── functionapp.bicep  # Function App (Flex Consumption) + RBAC roles
│       ├── search.bicep       # Azure AI Search
│       └── storage.bicep      # Blob + Table Storage
├── function_app/              # Azure Function — Custom Web API Skill
│   ├── function_app.py        # Metadata lookup from Table Storage
│   ├── host.json              # Functions runtime config
│   └── requirements.txt       # Function-specific Python deps
├── scripts/                   # Indexing pipeline (Python SDK)
│   ├── config.py              # Shared configuration
│   ├── create_index.py        # Index schema
│   ├── create_datasource.py   # Blob data source
│   ├── create_skillset.py     # Chunking + embedding + metadata skill
│   ├── create_indexer.py      # Blob indexer
│   ├── upload_sample_data.py  # Sample data upload
│   ├── query.py               # Standalone query test
│   └── run_all.py             # Full pipeline orchestrator
├── app/                       # Streamlit chat application
│   ├── main.py                # UI entry point
│   ├── agent.py               # Microsoft Agent Framework agent with @tool
│   └── search_client.py       # Hybrid search wrapper
├── sample_data/               # Sample HTML docs + metadata
├── tests/                     # Unit + integration tests
├── .env.example               # Required environment variables
└── requirements.txt           # Python dependencies (agent-framework-azure-ai, etc.)
```

## Running Tests

```bash
# Unit tests (no Azure resources needed)
python -m pytest tests/test_filter_extraction.py -v
python -m pytest tests/test_metadata_lookup.py -v

# Integration tests (requires live Azure resources)
python -m pytest tests/test_hybrid_query.py -v
```

## Security: Managed Identity

All Azure service-to-service communication uses **managed identity** (`DefaultAzureCredential`).
**No keys or connection strings** are stored in code or configuration.

RBAC role assignments provisioned by the Bicep templates:

| Principal | Resource | Role |
|---|---|---|
| Search Service | Storage Account | Storage Blob Data Reader |
| Search Service | AI Services | Cognitive Services OpenAI User |
| Function App | Storage Account | Storage Table Data Reader |
| Function App | Storage Account | Storage Blob Data Owner |
| Your user/SP | Search Service | Search Index Data Contributor |
| Your user/SP | Storage Account | Storage Blob Data Contributor + Table Data Contributor |
| Your user/SP | AI Services | Cognitive Services OpenAI User |

## Environment Variables

Set these in `.env` for the Streamlit app and indexing scripts (see `.env.example`):

| Variable | Description |
|---|---|
| `AZURE_AI_PROJECT_ENDPOINT` | Azure AI Foundry project endpoint |
| `AI_SEARCH_CONNECTION_NAME` | Search connection name in Foundry |
| `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Chat model deployment name (default: `gpt-4.1-mini`) |
| `AZURE_SEARCH_ENDPOINT` | AI Search service URL |
| `AZURE_SEARCH_INDEX_NAME` | Index name (default: `rag-html-index`) |
| `AZURE_STORAGE_ACCOUNT_URL` | Blob storage endpoint URL |
| `AZURE_STORAGE_RESOURCE_ID` | Full ARM resource ID of storage account |
| `AZURE_TABLE_ENDPOINT` | Table storage endpoint URL |
| `AZURE_FUNCTION_URL` | Azure Function URL for metadata skill |

The function app uses its own app settings (configured in Bicep):
`AzureWebJobsStorage__accountName`, `AZURE_TABLE_ENDPOINT`, `AZURE_TABLE_NAME`.
