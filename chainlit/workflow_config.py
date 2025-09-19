"""
Configuración de workflows
Permite cambiar fácilmente entre diferentes implementaciones
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Configuración de workflows disponibles
WORKFLOW_CONFIG = {
    "simple": "app.py",                    # LangChain simple
    "langgraph_old": "app-langgraph-old.py",  # LangGraph original
    "langgraph": "app-langgraph.py",      # LangGraph refactorizado
    "crewai": "app-crewai.py"             # CrewAI workflow
}

# Workflow por defecto
DEFAULT_WORKFLOW = os.getenv("CHAINLIT_WORKFLOW", "langgraph")

def get_workflow_file():
    """Retorna el archivo de workflow a usar"""
    return WORKFLOW_CONFIG.get(DEFAULT_WORKFLOW, WORKFLOW_CONFIG["langgraph"])

def get_available_workflows():
    """Retorna la lista de workflows disponibles"""
    return list(WORKFLOW_CONFIG.keys())

def get_workflow_description(workflow_name: str) -> str:
    """Retorna la descripción de un workflow"""
    descriptions = {
        "simple": "LangChain simple - Implementación básica con LangChain",
        "langgraph_old": "LangGraph original - Workflow con LangGraph (archivo original)",
        "langgraph": "LangGraph refactorizado - Workflow con LangGraph separado en módulos",
        "crewai": "CrewAI - Framework de múltiples agentes especializados"
    }
    return descriptions.get(workflow_name, "Workflow desconocido")
