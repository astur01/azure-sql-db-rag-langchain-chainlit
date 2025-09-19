#  Workflows RAG - LangGraph vs CrewAI

Este proyecto implementa la misma funcionalidad RAG (Retrieval Augmented Generation) usando dos frameworks diferentes: **LangGraph** y **CrewAI**.

##  Estructura de Archivos

```
chainlit/
 workflows/
    __init__.py
    rag_workflow.py          #  LangGraph workflow
    rag_workflow_crewai.py   #  CrewAI workflow
 app.py                       #  LangChain simple
 app-langgraph-old.py            #  LangGraph original
 app-langgraph.py             #  LangGraph refactorizado
 app-crewai.py               #  CrewAI application
 workflow_config.py          #  Configuración de workflows
 compare_workflows.py        #  Script de comparación
 requirements.txt
```

##  Workflows Disponibles

### 1. **LangGraph** (`app-langgraph.py`)
- **Framework**: LangGraph (extensión de LangChain)
- **Enfoque**: Workflow de estado con nodos y aristas
- **Ventajas**: 
  - Control granular del flujo
  - Estado persistente entre pasos
  - Fácil debugging
  - Integración nativa con LangChain

### 2. **CrewAI** (`app-crewai.py`)
- **Framework**: CrewAI
- **Enfoque**: Múltiples agentes especializados trabajando en equipo
- **Ventajas**:
  - Agentes especializados por tarea
  - Colaboración entre agentes
  - Roles y responsabilidades claras
  - Fácil escalabilidad

##  Cómo Usar

### **Opción 1: Usar Variable de Entorno**
```bash
# Usar LangGraph
export CHAINLIT_WORKFLOW=chainlit
chainlit run app-langgraph.py

# Usar CrewAI
export CHAINLIT_WORKFLOW=crewai
chainlit run app-crewai.py
```

### **Opción 2: Ejecutar Directamente**
```bash
# LangGraph
chainlit run app-langgraph.py

# CrewAI
chainlit run app-crewai.py
```

### **Opción 3: Usar Script de Comparación**
```bash
python compare_workflows.py
```

##  Comparación Detallada

| Aspecto | LangGraph | CrewAI |
|---------|-----------|--------|
| **Complejidad** | Media | Alta |
| **Control** | Alto | Medio |
| **Escalabilidad** | Media | Alta |
| **Debugging** | Fácil | Medio |
| **Colaboración** | Manual | Automática |
| **Roles** | Implícitos | Explícitos |
| **Memoria** | Manual | Automática |

##  Arquitectura

### **LangGraph Workflow**
```
Usuario  Chainlit  LangGraph  Azure OpenAI  Respuesta
                
            [Estado Persistente]
```

### **CrewAI Workflow**
```
Usuario  Chainlit  CrewAI  [Investigador  Analista  Asistente]  Respuesta
                
            [Colaboración Automática]
```

##  Configuración

### **Variables de Entorno Requeridas**
```bash
AZURE_OPENAI_ENDPOINT=your_endpoint
AZURE_OPENAI_KEY=your_key
AZURE_OPENAI_API_VERSION=2024-12-01-preview
AZURE_OPENAI_CHAT_DEPLOYMENT_NAME=gpt-4o
AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT_NAME=text-embedding-3-small
AZURE_SQL_CONNECTION_STRING=your_connection_string
```

### **Dependencias**
```bash
pip install -r requirements.txt
```

##  Rendimiento

### **LangGraph**
-  **Rápido**: Ejecución secuencial eficiente
-  **Memoria**: Control manual del estado
-  **Debugging**: Fácil seguimiento del flujo

### **CrewAI**
-  **Colaborativo**: Múltiples agentes trabajando juntos
-  **Especializado**: Cada agente tiene un rol específico
-  **Escalable**: Fácil agregar nuevos agentes

##  Cuándo Usar Cada Uno

### **Usa LangGraph cuando:**
- Necesitas control granular del flujo
- Quieres debugging fácil
- Tienes un workflow lineal simple
- Prefieres integración nativa con LangChain

### **Usa CrewAI cuando:**
- Necesitas múltiples especialistas
- Quieres colaboración automática
- Tienes tareas complejas que requieren diferentes habilidades
- Prefieres un enfoque más orientado a equipos

##  Personalización

### **Agregar Nuevo Agente en CrewAI**
```python
new_agent = Agent(
    role='Nuevo Especialista',
    goal='Objetivo específico',
    backstory='Historia del agente',
    tools=[custom_tool],
    llm=self.llm
)
```

### **Agregar Nuevo Nodo en LangGraph**
```python
workflow.add_node("nuevo_nodo", nueva_funcion)
workflow.add_edge("nodo_anterior", "nuevo_nodo")
```

##  Despliegue

### **Azure Container Apps**
```bash
# Desplegar con LangGraph
azd up

# Cambiar a CrewAI
export CHAINLIT_WORKFLOW=crewai
azd up
```

### **Docker**
```dockerfile
# Usar LangGraph por defecto
ENV CHAINLIT_WORKFLOW=chainlit

# O cambiar a CrewAI
ENV CHAINLIT_WORKFLOW=crewai
```

##  Ejemplos de Uso

### **Consulta Simple**
```
Usuario: "¿Qué sesiones hablan sobre IA?"
```

**LangGraph**: Busca  Analiza  Responde
**CrewAI**: Investigador busca  Analista analiza  Asistente responde

### **Consulta Compleja**
```
Usuario: "Compara las sesiones de IA con las de machine learning"
```

**LangGraph**: Workflow manual con múltiples pasos
**CrewAI**: Colaboración automática entre agentes especializados

##  Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature
3. Implementa tu workflow
4. Agrega tests
5. Envía un Pull Request

##  Licencia

MIT License - ver LICENSE file para detalles.
