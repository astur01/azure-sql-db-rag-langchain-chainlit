# Azure SQL DB RAG Solution con Azure Developer CLI

Esta solución implementa un patrón RAG (Retrieval Augmented Generation) usando Azure SQL Database, Langchain, LangGraph y Chainlit, desplegable con Azure Developer CLI (azd).

## Arquitectura

La solución incluye:

- **Azure SQL Database** con funciones vectoriales para almacenar y buscar embeddings
- **Azure OpenAI Service** con modelos de embedding y chat
- **Azure Functions** para automatizar la generación de embeddings
- **Azure App Service** para hospedar la aplicación Chainlit
- **Azure Key Vault** para almacenar secretos
- **Application Insights** para monitoreo

## Prerrequisitos

1. **Azure Developer CLI (azd)**: Instalar desde [aquí](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/install-azd)
2. **Azure CLI**: Instalar desde [aquí](https://docs.microsoft.com/en-us/cli/azure/install-azure-cli)
3. **.NET 8 SDK**: Para compilar Azure Functions
4. **Python 3.11**: Para la aplicación Chainlit
5. **Git**: Para control de versiones

## Despliegue con Azure Developer CLI

### 1. Inicializar el proyecto

```bash
azd init
```

### 2. Configurar el entorno

```bash
azd env new
```

Esto creará un nuevo entorno de Azure con un nombre único.

### 3. Desplegar la infraestructura

```bash
azd up
```

Este comando:
- Desplegará toda la infraestructura de Azure usando Bicep
- Compilará y desplegará las aplicaciones
- Configurará las variables de entorno

### 4. Desplegar solo la infraestructura

```bash
azd infra up
```

### 5. Desplegar solo las aplicaciones

```bash
azd deploy
```

## Configuración Post-Despliegue

### 1. Desplegar el esquema de base de datos

Después del despliegue inicial, necesitas ejecutar los scripts SQL para crear el esquema:

```bash
cd database
dotnet run
```

### 2. Configurar Azure OpenAI

1. Ve al portal de Azure
2. Navega al servicio Azure OpenAI creado
3. Despliega los modelos necesarios:
   - `text-embedding-3-small` para embeddings
   - `gpt-4` para chat

### 3. Verificar el despliegue

```bash
azd env get-values
```

## Estructura del Proyecto

```
 infra/                    # Infraestructura como código (Bicep)
    main.bicep           # Template principal de Bicep
    main.parameters.json # Parámetros de despliegue
 azure-function/          # Azure Functions (.NET)
 chainlit/               # Aplicación Chainlit (Python)
 database/               # Scripts de base de datos (.NET)
 azure.yaml             # Configuración de azd
 .env                   # Variables de entorno
```

## Comandos Útiles

### Gestión de entornos

```bash
# Listar entornos
azd env list

# Cambiar entorno
azd env select <environment-name>

# Eliminar entorno
azd env delete <environment-name>
```

### Monitoreo

```bash
# Ver logs de aplicación
azd monitor

# Ver estado de los servicios
azd status
```

### Desarrollo local

```bash
# Iniciar desarrollo local
azd auth login
azd up --local
```

## Solución de Problemas

### Error de permisos de Azure OpenAI

Si encuentras errores relacionados con Azure OpenAI:

1. Verifica que el servicio esté aprovisionado correctamente
2. Asegúrate de que los modelos estén desplegados
3. Verifica las claves de API en Key Vault

### Error de conexión a base de datos

1. Verifica que el firewall de SQL Server permita conexiones de Azure
2. Confirma que el esquema de base de datos esté desplegado
3. Verifica la cadena de conexión en las variables de entorno

### Error de despliegue de aplicaciones

1. Verifica que todas las dependencias estén instaladas
2. Revisa los logs de despliegue con `azd monitor`
3. Confirma que las variables de entorno estén configuradas correctamente

## Limpieza

Para eliminar todos los recursos:

```bash
azd down
```

## Contribución

1. Fork el repositorio
2. Crea una rama para tu feature
3. Haz commit de tus cambios
4. Push a la rama
5. Abre un Pull Request

## Licencia

Ver [LICENSE](LICENSE) para más detalles.
