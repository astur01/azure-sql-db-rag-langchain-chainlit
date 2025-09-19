"""
CrewAI Workflow para RAG (Retrieval Augmented Generation)
Este archivo contiene la lógica del workflow usando CrewAI
"""

import os
from typing import List, Dict, Any
from crewai import Agent, Task, Crew, Process
from crewai_tools import BaseTool
from langchain_openai import AzureChatOpenAI
from utilities import get_similar_sessions


class SessionSearchTool(BaseTool):
    """Herramienta personalizada para buscar sesiones similares"""
    
    name: str = "search_sessions"
    description: str = "Busca sesiones similares en la base de datos basándose en el texto de búsqueda"
    
    def _run(self, query: str) -> str:
        """Ejecuta la búsqueda de sesiones"""
        try:
            results = get_similar_sessions(query)
            if not results:
                return "No se encontraron sesiones similares para la consulta."
            
            # Formatear resultados
            formatted_results = []
            for result in results:
                formatted_results.append(f"""
                Sesión ID: {result.get('session_id', 'N/A')}
                Texto: {result.get('searched_text', 'N/A')}
                Speaker: {result.get('speaker', 'N/A')}
                Fecha: {result.get('created_at', 'N/A')}
                ---
                """)
            
            return "\n".join(formatted_results)
        except Exception as e:
            return f"Error al buscar sesiones: {str(e)}"


class RAGWorkflowCrewAI:
    """Clase que encapsula el workflow de CrewAI para RAG"""
    
    def __init__(self):
        """Inicializa el workflow con el modelo y herramientas"""
        self.llm = AzureChatOpenAI(
            openai_api_version=os.environ["AZURE_OPENAI_API_VERSION"],
            azure_deployment=os.environ["AZURE_OPENAI_CHAT_DEPLOYMENT_NAME"]
        )
        
        # Crear la herramienta de búsqueda
        self.search_tool = SessionSearchTool()
        
        # Crear los agentes
        self._create_agents()
        
        # Crear las tareas
        self._create_tasks()
        
        # Crear el crew
        self._create_crew()
    
    def _create_agents(self):
        """Crea los agentes del crew"""
        self.researcher_agent = Agent(
            role='Investigador de Sesiones',
            goal='Buscar y analizar sesiones relevantes en la base de datos',
            backstory="""Eres un investigador experto en análisis de sesiones. 
            Tu trabajo es encontrar las sesiones más relevantes basándose en 
            las consultas de los usuarios y proporcionar información detallada 
            sobre cada sesión encontrada.""",
            tools=[self.search_tool],
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )
        
        self.analyst_agent = Agent(
            role='Analista de Contenido',
            goal='Analizar y sintetizar la información de las sesiones encontradas',
            backstory="""Eres un analista experto en contenido de sesiones. 
            Tu trabajo es tomar la información de las sesiones encontradas 
            y proporcionar un análisis detallado, resumen y recomendaciones 
            basadas en el contenido.""",
            tools=[],
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )
        
        self.responder_agent = Agent(
            role='Asistente de Respuestas',
            goal='Proporcionar respuestas claras y útiles basadas en el análisis de sesiones',
            backstory="""Eres un asistente experto en proporcionar respuestas 
            claras y útiles. Tu trabajo es tomar el análisis de las sesiones 
            y formular una respuesta completa y profesional que ayude al usuario 
            a entender la información encontrada.""",
            tools=[],
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )
    
    def _create_tasks(self):
        """Crea las tareas del crew"""
        self.search_task = Task(
            description="""Busca sesiones relevantes en la base de datos para la consulta: {query}
            
            Instrucciones:
            1. Usa la herramienta de búsqueda para encontrar sesiones similares
            2. Proporciona detalles completos de cada sesión encontrada
            3. Incluye información sobre el speaker, fecha y contenido
            4. Si no encuentras sesiones relevantes, indícalo claramente""",
            agent=self.researcher_agent,
            expected_output="Lista detallada de sesiones encontradas con toda la información relevante"
        )
        
        self.analysis_task = Task(
            description="""Analiza las sesiones encontradas y proporciona un análisis detallado.
            
            Instrucciones:
            1. Revisa todas las sesiones encontradas
            2. Identifica patrones, temas principales y puntos clave
            3. Proporciona un resumen del contenido
            4. Destaca la información más relevante para la consulta original
            5. Sugiere posibles conexiones entre las sesiones""",
            agent=self.analyst_agent,
            expected_output="Análisis detallado de las sesiones con resumen y puntos clave",
            context=[self.search_task]
        )
        
        self.response_task = Task(
            description="""Proporciona una respuesta final clara y útil basada en el análisis.
            
            Instrucciones:
            1. Usa el análisis de sesiones para formular una respuesta completa
            2. Estructura la respuesta de manera clara y profesional
            3. Incluye referencias específicas a las sesiones encontradas
            4. Proporciona recomendaciones o próximos pasos si es apropiado
            5. Si no se encontraron sesiones relevantes, explica qué se puede hacer""",
            agent=self.responder_agent,
            expected_output="Respuesta final clara y profesional basada en el análisis de sesiones",
            context=[self.search_task, self.analysis_task]
        )
    
    def _create_crew(self):
        """Crea el crew con los agentes y tareas"""
        self.crew = Crew(
            agents=[self.researcher_agent, self.analyst_agent, self.responder_agent],
            tasks=[self.search_task, self.analysis_task, self.response_task],
            process=Process.sequential,
            verbose=True,
            memory=True
        )
    
    def get_crew(self):
        """Retorna el crew configurado"""
        return self.crew
    
    def execute_workflow(self, query: str) -> str:
        """Ejecuta el workflow completo con la consulta"""
        try:
            # Ejecutar el crew
            result = self.crew.kickoff(inputs={"query": query})
            return str(result)
        except Exception as e:
            return f"Error al ejecutar el workflow: {str(e)}"


# Instancia global del workflow
rag_workflow_crewai = RAGWorkflowCrewAI()
