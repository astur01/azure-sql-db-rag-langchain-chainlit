"""
Chainlit Application con LangGraph Workflow
Este archivo maneja solo la interfaz de usuario de Chainlit
"""

import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain.schema.runnable.config import RunnableConfig
import chainlit as cl

# Importar el workflow desde el módulo separado
from workflows.rag_workflow import rag_workflow

load_dotenv()


@cl.on_message
async def on_message(msg: cl.Message):
    """
    Maneja los mensajes del usuario usando el workflow de LangGraph
    """
    # Obtener el grafo y configuración
    graph = rag_workflow.get_graph()
    config = rag_workflow.create_config(cl.context.session.id)
    
    # Crear mensaje de respuesta
    final_answer = cl.Message(content="")
    
    try:
        # Ejecutar el workflow en modo streaming
        async for msg, metadata in cl.make_async(graph.stream)(
            {"messages": [HumanMessage(content=msg.content)]},
            stream_mode="messages",
            config=RunnableConfig(callbacks=[cl.LangchainCallbackHandler()], **config)
        ):
            # Solo mostrar mensajes del agente al usuario
            if metadata["langgraph_node"] == "agent":
                await final_answer.stream_token(msg.content)
                
    except Exception as e:
        # Manejar errores
        error_msg = cl.Message(content=f"Error: {str(e)}")
        await error_msg.send()
        return
    
    # Enviar respuesta final
    await final_answer.send()


@cl.on_chat_start
async def on_chat_start():
    """
    Inicializa la sesión de chat
    """
    welcome_msg = cl.Message(
        content="¡Hola! Soy tu asistente para buscar sesiones. ¿En qué puedo ayudarte?"
    )
    await welcome_msg.send()
