"""Create the skillset: text split → embedding → custom metadata lookup."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from azure.identity import DefaultAzureCredential
from azure.search.documents.indexes import SearchIndexerClient
from azure.search.documents.indexes.models import (
    SearchIndexerSkillset,
    SplitSkill,
    AzureOpenAIEmbeddingSkill,
    WebApiSkill,
    InputFieldMappingEntry,
    OutputFieldMappingEntry,
    SearchIndexerIndexProjection,
    SearchIndexerIndexProjectionSelector,
    SearchIndexerIndexProjectionsParameters,
)

import config

SKILLSET_NAME = f"{config.SEARCH_INDEX_NAME}-skillset"


def create_skillset() -> None:
    client = SearchIndexerClient(
        endpoint=config.SEARCH_ENDPOINT,
        credential=DefaultAzureCredential(),
    )

    # 1. Split skill — chunk large HTML text into pages
    split_skill = SplitSkill(
        name="split-skill",
        description="Split HTML content into chunks",
        text_split_mode="pages",
        context="/document",
        maximum_page_length=2000,
        page_overlap_length=500,
        inputs=[
            InputFieldMappingEntry(name="text", source="/document/content"),
        ],
        outputs=[
            OutputFieldMappingEntry(name="textItems", target_name="chunks"),
        ],
    )

    # 2. Embedding skill — vectorize each chunk
    embedding_skill = AzureOpenAIEmbeddingSkill(
        name="embedding-skill",
        description="Generate embeddings for each chunk",
        context="/document/chunks/*",
        resource_url=config.FOUNDRY_ENDPOINT,
        deployment_name=config.EMBEDDING_DEPLOYMENT,
        model_name="text-embedding-3-large",
        inputs=[
            InputFieldMappingEntry(name="text", source="/document/chunks/*"),
        ],
        outputs=[
            OutputFieldMappingEntry(name="embedding", target_name="content_vector"),
        ],
    )

    # 3. Custom Web API skill — lookup metadata from Azure Table Storage
    metadata_skill = WebApiSkill(
        name="metadata-lookup-skill",
        description="Lookup document metadata from Azure Table Storage",
        context="/document",
        uri=config.FUNCTION_URL,
        http_method="POST",
        batch_size=1,
        inputs=[
            InputFieldMappingEntry(
                name="metadata_storage_name",
                source="/document/metadata_storage_name",
            ),
        ],
        outputs=[
            OutputFieldMappingEntry(name="Area", target_name="Area"),
            OutputFieldMappingEntry(name="Type", target_name="Type"),
            OutputFieldMappingEntry(name="DateModified", target_name="DateModified"),
            OutputFieldMappingEntry(name="Jurisdiction", target_name="Jurisdiction"),
        ],
    )

    # Index projections — map parent doc + chunks into the index
    index_projections = SearchIndexerIndexProjection(
        selectors=[
            SearchIndexerIndexProjectionSelector(
                target_index_name=config.SEARCH_INDEX_NAME,
                parent_key_field_name="parent_id",
                source_context="/document/chunks/*",
                mappings=[
                    InputFieldMappingEntry(name="chunk_text", source="/document/chunks/*"),
                    InputFieldMappingEntry(name="content_vector", source="/document/chunks/*/content_vector"),
                    InputFieldMappingEntry(name="title", source="/document/metadata_storage_name"),
                    InputFieldMappingEntry(name="Area", source="/document/Area"),
                    InputFieldMappingEntry(name="Type", source="/document/Type"),
                    InputFieldMappingEntry(name="DateModified", source="/document/DateModified"),
                    InputFieldMappingEntry(name="Jurisdiction", source="/document/Jurisdiction"),
                    InputFieldMappingEntry(name="source_url", source="/document/metadata_storage_path"),
                ],
            ),
        ],
        parameters=SearchIndexerIndexProjectionsParameters(
            projection_mode="skipIndexingParentDocuments",
        ),
    )

    skillset = SearchIndexerSkillset(
        name=SKILLSET_NAME,
        description="Chunk, embed, and enrich HTML documents with metadata",
        skills=[split_skill, embedding_skill, metadata_skill],
        index_projection=index_projections,
    )

    result = client.create_or_update_skillset(skillset)
    print(f"✅ Skillset '{result.name}' created/updated successfully")


if __name__ == "__main__":
    create_skillset()
