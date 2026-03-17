// Azure AI Foundry resource with project and model deployments.
//
// This uses the new Foundry resource pattern:
//   - CognitiveServices/accounts  (kind: AIServices + allowProjectManagement)
//   - CognitiveServices/accounts/projects  (developer API surface)
//   - CognitiveServices/accounts/deployments  (model deployments)
//
// Reference: https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep

param baseName string
param location string
param embeddingDeploymentName string
param chatDeploymentName string

// ── Foundry account (AI Services with project management) ──
resource foundryAccount 'Microsoft.CognitiveServices/accounts@2025-06-01' = {
  name: '${baseName}-foundry'
  location: location
  kind: 'AIServices'
  sku: {
    name: 'S0'
  }
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    allowProjectManagement: true
    customSubDomainName: '${baseName}-foundry'
    publicNetworkAccess: 'Enabled'
    disableLocalAuth: false
  }
}

// ── Project (groups agents, files, and developer API access) ──
resource project 'Microsoft.CognitiveServices/accounts/projects@2025-06-01' = {
  parent: foundryAccount
  name: '${baseName}-project'
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    displayName: '${baseName} RAG Search Project'
    description: 'RAG HTML document search with metadata filters'
  }
}

// ── Model deployments ──
resource embeddingDeployment 'Microsoft.CognitiveServices/accounts/deployments@2025-06-01' = {
  parent: foundryAccount
  name: embeddingDeploymentName
  sku: {
    name: 'GlobalStandard'
    capacity: 120
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: 'text-embedding-3-large'
      version: '1'
    }
  }
}

resource chatDeployment 'Microsoft.CognitiveServices/accounts/deployments@2025-06-01' = {
  parent: foundryAccount
  name: chatDeploymentName
  sku: {
    name: 'GlobalStandard'
    capacity: 40
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: 'gpt-4.1-mini'
      version: '2025-04-14'
    }
  }
  dependsOn: [embeddingDeployment]
}

output endpoint string = foundryAccount.properties.endpoint
output accountId string = foundryAccount.id
output projectName string = project.name
output principalId string = foundryAccount.identity.principalId
