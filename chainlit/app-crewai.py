"""
Chainlit Application con CrewAI Workflow
Este archivo maneja la interfaz de usuario de Chainlit usando CrewAI
"""

import os
from dotenv import load_dotenv
import chainlit as cl

# Importar el workflow desde el módulo separado
from workflows.rag_workflow_crewai import rag_workflow_crewai

load_dotenv()


@cl.on_message
async def on_message(msg: cl.Message):
    """
    Maneja los mensajes del usuario usando el workflow de CrewAI
    """
    # Crear mensaje de respuesta
    final_answer = cl.Message(content="")
    
    try:
        # Mostrar mensaje de procesamiento
        processing_msg = cl.Message(content=" Procesando tu consulta con CrewAI...")
        await processing_msg.send()
        
        # Ejecutar el workflow de CrewAI
        result = rag_workflow_crewai.execute_workflow(msg.content)
        
        # Enviar la respuesta
        final_answer.content = result
        await final_answer.send()
        
    except Exception as e:
        # Manejar errores
        error_msg = cl.Message(content=f" Error: {str(e)}")
        await error_msg.send()
        return


@cl.on_chat_start
async def on_chat_start():
    """
    Inicializa la sesión de chat
    """
    welcome_msg = cl.Message(
        content=""" ¡Hola! Soy tu asistente CrewAI para buscar sesiones.

**¿Qué es CrewAI?**
CrewAI es un framework que utiliza múltiples agentes especializados trabajando en equipo:
-  **Investigador**: Busca sesiones relevantes en la base de datos
-  **Analista**: Analiza y sintetiza la información encontrada  
-  **Asistente**: Proporciona respuestas claras y útiles

**¿En qué puedo ayudarte?**"""
    )
    await welcome_msg.send()


@cl.on_chat_end
async def on_chat_end():
    """
    Maneja el final de la sesión de chat
    """
    goodbye_msg = cl.Message(
        content=" ¡Gracias por usar CrewAI! Hasta la próxima."
    )
    await goodbye_msg.send()
