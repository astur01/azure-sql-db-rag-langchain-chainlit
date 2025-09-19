"""
LangGraph Workflow para RAG (Retrieval Augmented Generation)
Este archivo contiene la lógica del workflow sin dependencias de Chainlit
"""

import os
from typing import Literal
from langchain_openai import AzureChatOpenAI
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph, MessagesState
from langgraph.prebuilt import ToolNode
from utilities import get_similar_sessions


class RAGWorkflow:
    """Clase que encapsula el workflow de LangGraph para RAG"""
    
    def __init__(self):
        """Inicializa el workflow con el modelo y herramientas"""
        self.tools = [get_similar_sessions]
        self.model = AzureChatOpenAI(
            openai_api_version=os.environ["AZURE_OPENAI_API_VERSION"],
            azure_deployment=os.environ["AZURE_OPENAI_CHAT_DEPLOYMENT_NAME"]
        )
        self.model = self.model.bind_tools(self.tools)
        
        # Crear el grafo
        self._build_workflow()
        
    def _should_continue(self, state: MessagesState) -> Literal["tools", END]:
        """Decide si continuar con herramientas o terminar"""
        messages = state["messages"]
        last_message = messages[-1]
        
        if last_message.tool_calls:
            return "tools"
        return END
    
    def _call_model(self, state: MessagesState):
        """Llama al modelo de IA"""
        messages = state["messages"]
        response = self.model.invoke(messages)
        return {"messages": [response]}
    
    def _build_workflow(self):
        """Construye el workflow de LangGraph"""
        # Crear nodos
        tool_node = ToolNode(tools=self.tools)
        
        # Crear el grafo
        workflow = StateGraph(MessagesState)
        
        # Agregar nodos
        workflow.add_node("agent", self._call_model)
        workflow.add_node("tools", tool_node)
        
        # Agregar conexiones
        workflow.add_edge(START, "agent")
        workflow.add_conditional_edges("agent", self._should_continue)
        workflow.add_edge("tools", "agent")
        
        # Compilar con checkpointer
        checkpointer = MemorySaver()
        self.graph = workflow.compile(checkpointer=checkpointer)
    
    def get_graph(self):
        """Retorna el grafo compilado"""
        return self.graph
    
    def create_config(self, thread_id: str):
        """Crea la configuración para el thread"""
        return {"configurable": {"thread_id": thread_id}}


# Instancia global del workflow
rag_workflow = RAGWorkflow()
