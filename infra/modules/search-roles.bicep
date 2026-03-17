// Cross-service RBAC: Search service needs access to Storage and Foundry
param searchPrincipalId string
param storageAccountName string
param foundryAccountId string

resource storageAccount 'Microsoft.Storage/storageAccounts@2023-01-01' existing = {
  name: storageAccountName
}

resource foundryAccount 'Microsoft.CognitiveServices/accounts@2025-06-01' existing = {
  name: last(split(foundryAccountId, '/'))
}

// Search → Storage: read blobs during indexing
resource searchBlobReader 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(storageAccount.id, searchPrincipalId, '2a2b9908-6ea1-4ae2-8e65-a410df84e7d1')
  scope: storageAccount
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '2a2b9908-6ea1-4ae2-8e65-a410df84e7d1') // Storage Blob Data Reader
    principalId: searchPrincipalId
    principalType: 'ServicePrincipal'
  }
}

// Search → Foundry: call embedding model for vectorizer + embedding skill
resource searchOpenAIUser 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(foundryAccount.id, searchPrincipalId, '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd')
  scope: foundryAccount
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd') // Cognitive Services OpenAI User
    principalId: searchPrincipalId
    principalType: 'ServicePrincipal'
  }
}
