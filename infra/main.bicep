// Main orchestrator — deploys all Azure resources for the RAG HTML Search POC
targetScope = 'subscription'

@minLength(1)
@maxLength(64)
@description('Name of the environment (used by azd to generate resource group and resource names)')
param environmentName string

@description('Azure region for resources')
param location string

@description('Base name prefix for all resources (defaults to environmentName)')
param baseName string = environmentName

@description('Embedding model deployment name')
param embeddingDeploymentName string = 'text-embedding-3-large'

@description('Chat model deployment name')
param chatDeploymentName string = 'gpt-4.1-mini'

@description('Principal ID of the deploying user or service principal (for RBAC). Leave empty to skip user role assignments.')
param principalId string = ''

@description('Principal type: User for interactive login, ServicePrincipal for CI/CD')
param principalType string = 'User'

// ── Resource Group ──
resource rg 'Microsoft.Resources/resourceGroups@2021-04-01' = {
  name: 'rg-${environmentName}'
  location: location
  tags: {
    'azd-env-name': environmentName
  }
}

// ── Storage (Blob + Table) ──
module storage 'modules/storage.bicep' = {
  name: 'storage'
  scope: rg
  params: {
    baseName: baseName
    location: location
  }
}

// ── Azure AI Search ──
module search 'modules/search.bicep' = {
  name: 'search'
  scope: rg
  params: {
    baseName: baseName
    location: location
  }
}

// ── Azure AI Services (Foundry-compatible — replaces standalone OpenAI) ──
module foundry 'modules/foundry.bicep' = {
  name: 'foundry'
  scope: rg
  params: {
    baseName: baseName
    location: location
    embeddingDeploymentName: embeddingDeploymentName
    chatDeploymentName: chatDeploymentName
  }
}

// ── Function App (Custom Web API Skill) ──
module functionApp 'modules/functionapp.bicep' = {
  name: 'functionApp'
  scope: rg
  params: {
    baseName: baseName
    location: location
    storageAccountName: storage.outputs.accountName
    tableEndpoint: storage.outputs.tableEndpoint
    tableName: 'DocumentMetadata'
  }
}

// ── Outputs (endpoints only — no keys) ──
output searchEndpoint string = search.outputs.endpoint
output storageAccountUrl string = storage.outputs.blobEndpoint
output tableEndpoint string = storage.outputs.tableEndpoint
output foundryEndpoint string = foundry.outputs.endpoint
output foundryProjectName string = foundry.outputs.projectName
output functionAppUrl string = functionApp.outputs.functionAppUrl
output AZURE_FUNCTION_APP_NAME string = functionApp.outputs.functionAppName

// ── Cross-service RBAC (Search ↔ Storage, Search ↔ Foundry) ──
module searchRoles 'modules/search-roles.bicep' = {
  name: 'searchRoles'
  scope: rg
  params: {
    searchPrincipalId: search.outputs.principalId
    storageAccountName: storage.outputs.accountName
    foundryAccountId: foundry.outputs.accountId
  }
}

// ── User / deployer RBAC (Storage + Search + AI Services) ──
// Only deployed when principalId is provided (set AZURE_PRINCIPAL_ID via `azd env set AZURE_PRINCIPAL_ID <your-object-id>`)
module userRoles 'modules/user-roles.bicep' = if (!empty(principalId)) {
  name: 'userRoles'
  scope: rg
  params: {
    principalId: principalId
    principalType: principalType
    storageAccountName: storage.outputs.accountName
    searchServiceName: '${baseName}-search'
    foundryAccountName: '${baseName}-foundry'
  }
}
