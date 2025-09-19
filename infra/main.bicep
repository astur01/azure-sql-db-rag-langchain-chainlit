@description('Ubicación para todos los recursos')
param location string = resourceGroup().location

@description('Nombre del entorno')
param environmentName string = 'dev'

@description('Prefijo para nombres de recursos')
param resourcePrefix string = 'rag'

// Variables derivadas
var resourceSuffix = '${resourcePrefix}-${environmentName}'
var tags = {
  Environment: environmentName
  Project: 'RAG-Solution'
  ManagedBy: 'Azure-Developer-CLI'
}

// Storage Account para Azure Functions
resource storageAccount 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: '${replace(resourcePrefix, '-', '')}${environmentName}storage'
  location: location
  tags: tags
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    supportsHttpsTrafficOnly: true
    minimumTlsVersion: 'TLS1_2'
  }
}

// Key Vault para secretos
resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: '${resourceSuffix}-kv'
  location: location
  tags: tags
  properties: {
    sku: {
      family: 'A'
      name: 'standard'
    }
    tenantId: subscription().tenantId
    accessPolicies: []
    enabledForDeployment: false
    enabledForDiskEncryption: false
    enabledForTemplateDeployment: true
    enableRbacAuthorization: true
    publicNetworkAccess: 'Enabled'
  }
}

// Log Analytics Workspace
resource logAnalyticsWorkspace 'Microsoft.OperationalInsights/workspaces@2022-10-01' = {
  name: '${resourceSuffix}-logs'
  location: location
  tags: tags
  properties: {
    sku: {
      name: 'PerGB2018'
    }
    retentionInDays: 30
  }
}

// Application Insights
resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: '${resourceSuffix}-insights'
  location: location
  tags: tags
  kind: 'web'
  properties: {
    Application_Type: 'web'
    Request_Source: 'rest'
    WorkspaceResourceId: logAnalyticsWorkspace.id
  }
}

// Servidor SQL
resource sqlServer 'Microsoft.Sql/servers@2023-02-01-preview' = {
  name: '${resourceSuffix}-sql'
  location: location
  tags: tags
  properties: {
    administratorLogin: 'sqladmin'
    administratorLoginPassword: 'TempPassword123!'
    version: '12.0'
    minimalTlsVersion: '1.2'
  }
}

// Firewall rule para permitir servicios de Azure
resource sqlServerFirewallRule 'Microsoft.Sql/servers/firewallRules@2023-02-01-preview' = {
  parent: sqlServer
  name: 'AllowAzureServices'
  properties: {
    startIpAddress: '0.0.0.0'
    endIpAddress: '0.0.0.0'
  }
}

// Base de datos SQL
resource sqlDatabase 'Microsoft.Sql/servers/databases@2023-02-01-preview' = {
  parent: sqlServer
  name: '${resourceSuffix}-db'
  location: location
  tags: tags
  sku: {
    name: 'Basic'
  }
  properties: {
    collation: 'SQL_Latin1_General_CP1_CI_AS'
    maxSizeBytes: 2147483648 // 2GB
    catalogCollation: 'SQL_Latin1_General_CP1_CI_AS'
    zoneRedundant: false
    readScale: 'Disabled'
    autoPauseDelay: 60
  }
}

// Azure AI Foundry Project (Simplificado - Solo Proyecto)
resource aiProject 'Microsoft.MachineLearningServices/workspaces@2024-04-01' = {
  name: '${resourceSuffix}-ai-project'
  location: location
  tags: tags
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    friendlyName: 'RAG Solution AI Project'
    description: 'AI Project for RAG solution with OpenAI models'
    keyVault: keyVault.id
    storageAccount: storageAccount.id
    applicationInsights: appInsights.id
    containerRegistry: null
    hbiWorkspace: false
    allowPublicAccessWhenBehindVnet: false
    v1LegacyMode: false
    enableDataIsolation: false
    allowAadTenantIdForCrossTenantScenarios: false
    managedNetwork: null
    networkAcls: null
    primaryUserAssignedIdentity: null
    systemDatastoresAuthMode: 'AccessKey'
    v1LegacyMode: false
  }
}

// Chat Endpoint para GPT-4o
resource chatEndpoint 'Microsoft.MachineLearningServices/workspaces/onlineEndpoints@2024-04-01' = {
  parent: aiProject
  name: '${resourceSuffix}-chat-endpoint'
  location: location
  tags: tags
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    authMode: 'Key'
    description: 'Chat endpoint for GPT-4o model'
    compute: '${aiProject.id}/computes/chat-compute'
    properties: {
      'azureml.workspace': aiProject.id
    }
  }
}

// Chat Deployment para GPT-4o
resource chatDeployment 'Microsoft.MachineLearningServices/workspaces/onlineEndpoints/deployments@2024-04-01' = {
  parent: chatEndpoint
  name: 'gpt-4o'
  location: location
  tags: tags
  properties: {
    endpointComputeType: 'Managed'
    instanceType: 'Standard_DS3_v2'
    instanceCount: 1
    scaleSettings: {
      scaleType: 'Manual'
      instanceCount: 1
    }
    model: {
      modelType: 'OpenAI'
      modelId: 'gpt-4o'
      modelVersion: '2024-11-20'
    }
    environmentImageRequest: {
      name: 'openai-chat'
      version: '1'
    }
    environmentVariables: {
      'AZURE_OPENAI_API_VERSION': '2024-12-01-preview'
    }
  }
}

// Embeddings Endpoint para text-embedding-3-small
resource embeddingsEndpoint 'Microsoft.MachineLearningServices/workspaces/onlineEndpoints@2024-04-01' = {
  parent: aiProject
  name: '${resourceSuffix}-embeddings-endpoint'
  location: location
  tags: tags
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    authMode: 'Key'
    description: 'Embeddings endpoint for text-embedding-3-small model'
    compute: '${aiProject.id}/computes/embeddings-compute'
    properties: {
      'azureml.workspace': aiProject.id
    }
  }
}

// Embeddings Deployment para text-embedding-3-small
resource embeddingsDeployment 'Microsoft.MachineLearningServices/workspaces/onlineEndpoints/deployments@2024-04-01' = {
  parent: embeddingsEndpoint
  name: 'text-embedding-3-small'
  location: location
  tags: tags
  properties: {
    endpointComputeType: 'Managed'
    instanceType: 'Standard_DS2_v2'
    instanceCount: 1
    scaleSettings: {
      scaleType: 'Manual'
      instanceCount: 1
    }
    model: {
      modelType: 'OpenAI'
      modelId: 'text-embedding-3-small'
      modelVersion: 'latest'
    }
    environmentImageRequest: {
      name: 'openai-embeddings'
      version: '1'
    }
    environmentVariables: {
      'AZURE_OPENAI_API_VERSION': '2024-12-01-preview'
    }
  }
}

// Container Apps Environment
resource containerAppsEnvironment 'Microsoft.App/managedEnvironments@2023-05-01' = {
  name: '${resourceSuffix}-env'
  location: location
  tags: tags
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: logAnalyticsWorkspace.properties.customerId
        sharedKey: logAnalyticsWorkspace.listKeys().primarySharedKey
      }
    }
  }
}

// App Service Plan para Azure Functions
resource appServicePlan 'Microsoft.Web/serverfarms@2023-01-01' = {
  name: '${resourceSuffix}-plan'
  location: location
  tags: tags
  sku: {
    name: 'B1'
    capacity: 1
  }
  kind: 'linux'
  properties: {
    reserved: true
  }
}

// Function App
resource functionApp 'Microsoft.Web/sites@2023-01-01' = {
  name: '${resourceSuffix}-func'
  location: location
  tags: tags
  kind: 'functionapp,linux'
  properties: {
    serverFarmId: appServicePlan.id
    siteConfig: {
      linuxFxVersion: 'PYTHON|3.11'|linuxFxVersion: 'PYTHON|3.11'
      appSettings: [
        {
          name: 'AzureWebJobsStorage'
          value: 'DefaultEndpointsProtocol=https;AccountName=${storageAccount.name};EndpointSuffix=${environment().suffixes.storage};AccountKey=${storageAccount.listKeys().keys[0].value}'
        }
        {
          name: 'FUNCTIONS_WORKER_RUNTIME'
          value: 'dotnet-isolated'
        }
        {
          name: 'FUNCTIONS_EXTENSION_VERSION'
          value: '~4'
        }
        {
          name: 'AZURE_SQL_CONNECTION_STRING'
          value: 'Server=tcp:${sqlServer.properties.fullyQualifiedDomainName},1433;Initial Catalog=${sqlDatabase.name};Persist Security Info=False;Authentication=Active Directory Default;MultipleActiveResultSets=False;Encrypt=True;Connection Timeout=30;'
        }
        {
          name: 'AZURE_OPENAI_ENDPOINT'
          value: chatEndpoint.properties.scoringUri
        }
        {
          name: 'AZURE_OPENAI_KEY'
          value: chatEndpoint.listKeys().primaryKey
        }
        {
          name: 'AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT_NAME'
          value: 'text-embedding-3-small'
        }
        {
          name: 'AZURE_OPENAI_CHAT_DEPLOYMENT_NAME'
          value: 'gpt-4o'
        }
        {
          name: 'APPINSIGHTS_INSTRUMENTATIONKEY'
          value: appInsights.properties.InstrumentationKey
        }
      ]
    }
  }
}

// Container App para Chainlit
resource chainlitContainerApp 'Microsoft.App/containerApps@2023-05-01' = {
  name: '${resourceSuffix}-chainlit'
  location: location
  tags: tags
  properties: {
    managedEnvironmentId: containerAppsEnvironment.id
    configuration: {
      ingress: {
        external: true
        targetPort: 8000
        transport: 'http'
      }
      registries: []
    }
    template: {
      containers: [
        {
          name: 'chainlit'
          image: 'mcr.microsoft.com/azuredocs/containerapps-helloworld:latest'
          resources: {
            cpu: json('0.5')
            memory: '1Gi'
          }
          env: [
            {
              name: 'AZURE_SQL_CONNECTION_STRING'
              value: 'Server=tcp:${sqlServer.properties.fullyQualifiedDomainName},1433;Initial Catalog=${sqlDatabase.name};Persist Security Info=False;Authentication=Active Directory Default;MultipleActiveResultSets=False;Encrypt=True;Connection Timeout=30;'
            }
            {
              name: 'AZURE_OPENAI_ENDPOINT'
              value: chatEndpoint.properties.scoringUri
            }
            {
              name: 'AZURE_OPENAI_KEY'
              value: chatEndpoint.listKeys().primaryKey
            }
            {
              name: 'AZURE_OPENAI_API_VERSION'
              value: '2024-12-01-preview'
            }
            {
              name: 'AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT_NAME'
              value: 'text-embedding-3-small'
            }
            {
              name: 'AZURE_OPENAI_CHAT_DEPLOYMENT_NAME'
              value: 'gpt-4o'
            }
            {
              name: 'APPINSIGHTS_INSTRUMENTATIONKEY'
              value: appInsights.properties.InstrumentationKey
            }
            {
              name: 'CHAINLIT_HOST'
              value: '0.0.0.0'
            }
            {
              name: 'CHAINLIT_PORT'
              value: '8000'
            }
          ]
        }
      ]
      scale: {
        minReplicas: 0
        maxReplicas: 10
        rules: [
          {
            name: 'http-scaling'
            http: {
              metadata: {
                concurrentRequests: '10'
              }
            }
          }
        ]
      }
    }
  }
}

// Outputs para azd
output AZURE_SQL_CONNECTION_STRING string = 'Server=tcp:${sqlServer.properties.fullyQualifiedDomainName},1433;Initial Catalog=${sqlDatabase.name};Persist Security Info=False;Authentication=Active Directory Default;MultipleActiveResultSets=False;Encrypt=True;Connection Timeout=30;'
output AZURE_OPENAI_ENDPOINT string = chatEndpoint.properties.scoringUri
output AZURE_OPENAI_KEY string = chatEndpoint.listKeys().primaryKey
output AZURE_OPENAI_API_VERSION string = '2024-12-01-preview'
output AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT_NAME string = 'text-embedding-3-small'
output AZURE_OPENAI_CHAT_DEPLOYMENT_NAME string = 'gpt-4o'
output APPINSIGHTS_INSTRUMENTATIONKEY string = appInsights.properties.InstrumentationKey
output AZURE_WEBJOBS_STORAGE string = 'DefaultEndpointsProtocol=https;AccountName=${storageAccount.name};EndpointSuffix=${environment().suffixes.storage};AccountKey=${storageAccount.listKeys().keys[0].value}'
output AZURE_KEY_VAULT_NAME string = keyVault.name
output AZURE_SQL_SERVER_NAME string = sqlServer.name
output AZURE_SQL_DATABASE_NAME string = sqlDatabase.name
output AZURE_FUNCTION_APP_NAME string = functionApp.name
output AZURE_CHAINLIT_APP_NAME string = chainlitContainerApp.name
output AZURE_APP_INSIGHTS_NAME string = appInsights.name
output AZURE_LOG_ANALYTICS_WORKSPACE_NAME string = logAnalyticsWorkspace.name
output AZURE_CONTAINER_APPS_ENVIRONMENT_NAME string = containerAppsEnvironment.name
output AZURE_AI_PROJECT_NAME string = aiProject.name
output AZURE_CHAT_ENDPOINT_NAME string = chatEndpoint.name
output AZURE_EMBEDDINGS_ENDPOINT_NAME string = embeddingsEndpoint.name
