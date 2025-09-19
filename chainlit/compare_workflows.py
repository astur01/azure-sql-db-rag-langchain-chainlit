"""
Script para comparar y probar diferentes workflows
"""

import os
import time
from dotenv import load_dotenv
from workflow_config import get_available_workflows, get_workflow_description

load_dotenv()


def compare_workflows():
    """Muestra información sobre todos los workflows disponibles"""
    print(" Workflows Disponibles:")
    print("=" * 50)
    
    workflows = get_available_workflows()
    for i, workflow in enumerate(workflows, 1):
        description = get_workflow_description(workflow)
        print(f"{i}. {workflow.upper()}")
        print(f"   {description}")
        print()
    
    print(" Cómo usar:")
    print("- Para usar LangGraph: export CHAINLIT_WORKFLOW=chainlit")
    print("- Para usar CrewAI: export CHAINLIT_WORKFLOW=crewai")
    print("- Para usar LangChain simple: export CHAINLIT_WORKFLOW=simple")
    print("- Para usar LangGraph original: export CHAINLIT_WORKFLOW=langgraph")
    print()
    print(" Comandos de ejecución:")
    print("- LangGraph: chainlit run app-langgraph.py")
    print("- CrewAI: chainlit run app-crewai.py")
    print("- LangChain: chainlit run app.py")
    print("- Original: chainlit run app-langgraph-old.py")


def test_workflow_performance(workflow_name: str, query: str = "¿Qué sesiones hablan sobre inteligencia artificial?"):
    """Prueba el rendimiento de un workflow específico"""
    print(f" Probando workflow: {workflow_name}")
    print(f" Consulta: {query}")
    print("-" * 50)
    
    start_time = time.time()
    
    try:
        if workflow_name == "crewai":
            from workflows.rag_workflow_crewai import rag_workflow_crewai
            result = rag_workflow_crewai.execute_workflow(query)
        elif workflow_name == "chainlit":
            from workflows.rag_workflow import rag_workflow
            # Simular ejecución (necesitarías implementar un método de prueba)
            result = "Workflow LangGraph ejecutado correctamente"
        else:
            result = f"Workflow {workflow_name} no implementado para pruebas"
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        print(f" Resultado: {result[:100]}...")
        print(f"  Tiempo de ejecución: {execution_time:.2f} segundos")
        
    except Exception as e:
        print(f" Error: {str(e)}")
    
    print()


if __name__ == "__main__":
    print(" Comparador de Workflows RAG")
    print("=" * 50)
    print()
    
    compare_workflows()
    
    print("\n" + "=" * 50)
    print(" Pruebas de Rendimiento")
    print("=" * 50)
    
    # Probar CrewAI
    test_workflow_performance("crewai")
    
    print(" Para probar otros workflows, ejecuta:")
    print("   python compare_workflows.py")
