import logging
import os
import json
import pyodbc
from azure.functions import HttpRequest, HttpResponse
from azure.identity import DefaultAzureCredential
from azure.ai.openai import AzureOpenAI
import azure.functions as func

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configurar Azure OpenAI
def get_openai_client():
    """Obtiene el cliente de Azure OpenAI"""
    try:
        credential = DefaultAzureCredential()
        client = AzureOpenAI(
            azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
            api_key=os.environ["AZURE_OPENAI_KEY"],
            api_version=os.environ["AZURE_OPENAI_API_VERSION"]
        )
        return client
    except Exception as e:
        logger.error(f"Error configurando Azure OpenAI: {str(e)}")
        raise

def get_sql_connection():
    """Obtiene la conexión a SQL Database"""
    try:
        connection_string = os.environ["AZURE_SQL_CONNECTION_STRING"]
        connection = pyodbc.connect(connection_string)
        return connection
    except Exception as e:
        logger.error(f"Error conectando a SQL Database: {str(e)}")
        raise

def get_embedding(text: str) -> list:
    """Obtiene el embedding del texto usando Azure OpenAI"""
    try:
        client = get_openai_client()
        response = client.embeddings.create(
            model=os.environ["AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT_NAME"],
            input=text
        )
        return response.data[0].embedding
    except Exception as e:
        logger.error(f"Error obteniendo embedding: {str(e)}")
        raise

def process_session(session_id: str, searched_text: str, speaker: str) -> dict:
    """Procesa una sesión y genera embeddings"""
    try:
        # Obtener embedding
        embedding = get_embedding(searched_text)
        
        # Conectar a la base de datos
        conn = get_sql_connection()
        cursor = conn.cursor()
        
        # Insertar o actualizar la sesión
        cursor.execute("""
            MERGE web.sessions AS target
            USING (SELECT ? AS session_id, ? AS searched_text, ? AS speaker, ? AS embeddings) AS source
            ON target.session_id = source.session_id
            WHEN MATCHED THEN
                UPDATE SET searched_text = source.searched_text, 
                          speaker = source.speaker, 
                          embeddings = source.embeddings,
                          updated_at = GETUTCDATE()
            WHEN NOT MATCHED THEN
                INSERT (session_id, searched_text, speaker, embeddings, created_at, updated_at)
                VALUES (source.session_id, source.searched_text, source.speaker, source.embeddings, GETUTCDATE(), GETUTCDATE());
        """, session_id, searched_text, speaker, str(embedding))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"Sesión {session_id} procesada exitosamente")
        return {
            "success": True,
            "session_id": session_id,
            "message": "Sesión procesada exitosamente"
        }
        
    except Exception as e:
        logger.error(f"Error procesando sesión {session_id}: {str(e)}")
        return {
            "success": False,
            "session_id": session_id,
            "error": str(e)
        }

def main(req: HttpRequest) -> HttpResponse:
    """Función principal que procesa las solicitudes HTTP"""
    try:
        # Obtener datos del request
        req_body = req.get_json()
        
        if not req_body:
            return HttpResponse(
                json.dumps({"error": "No se proporcionaron datos"}),
                status_code=400,
                mimetype="application/json"
            )
        
        # Extraer datos de la sesión
        session_id = req_body.get("session_id")
        searched_text = req_body.get("searched_text")
        speaker = req_body.get("speaker", "Unknown")
        
        if not session_id or not searched_text:
            return HttpResponse(
                json.dumps({"error": "session_id y searched_text son requeridos"}),
                status_code=400,
                mimetype="application/json"
            )
        
        # Procesar la sesión
        result = process_session(session_id, searched_text, speaker)
        
        if result["success"]:
            return HttpResponse(
                json.dumps(result),
                status_code=200,
                mimetype="application/json"
            )
        else:
            return HttpResponse(
                json.dumps(result),
                status_code=500,
                mimetype="application/json"
            )
            
    except Exception as e:
        logger.error(f"Error en la función principal: {str(e)}")
        return HttpResponse(
            json.dumps({"error": f"Error interno del servidor: {str(e)}"}),
            status_code=500,
            mimetype="application/json"
        )
