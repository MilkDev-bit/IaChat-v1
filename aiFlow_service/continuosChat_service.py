from langchain_ollama import OllamaLLM
from mongoengine import connect, disconnect

from services import UserService, SessionService
from dto import ConversationContinueDto

from ai_utils import ConnectionModelStandard
from ai_utils.AgentBuilder import crear_agente_executor, formatear_historial_chat
from utils import convert_objectid

class ContinuousChatService:
    def __init__(self):
        """
        Inicializa la conexión al modelo y guarda la instancia del LLM.
        """
        self.connection_model = ConnectionModelStandard()
        self.llm = self.connection_model.get_llm()

    def continue_chat_chain(
        self,
        data: ConversationContinueDto,
        user_service: UserService = None,
        session_service: SessionService = None
    ):
        """
        Continúa una conversación existente usando el agente basado en roles.
        """
        try:
            print(f"Continuando conversación para usuario: {data.user_id}, sesión: {data.session_id}")
            
            user = user_service.get_user_by_id_object(data.user_id)
            if not user:
                raise ValueError("User not found")
            
            user_role = user.role
            print(f"👤 Rol del usuario: {user_role}")

            session = session_service.get_session_by_id(data.session_id)
            if not session:
                raise ValueError("Session not found")

            print(f"Guardando mensaje del usuario: {data.messages[:50]}...")
            session = session_service.updateSession(
                session_id=data.session_id, 
                messageLocal=data.messages, 
                participantLocal='user'
            )

            messages = session.get('messages', [])
            print(f"Mensajes en sesión después de actualizar: {len(messages)}")

            historial_chat = formatear_historial_chat(messages)
            print(f"Historial de chat formateado: {len(historial_chat)} mensajes")

            print(f"Creando agente para rol: {user_role}")
            agente_executor = crear_agente_executor(self.llm, user_role)

            print("Invocando agente...")
            respuesta_agente = agente_executor.invoke({
                "input": data.messages,
                "chat_history": historial_chat,
                "user_id": str(data.user_id)
            })
            
            respuesta_string = respuesta_agente["output"]
            print(f"Respuesta del agente: {respuesta_string[:100]}...")

            print("Guardando respuesta del bot...")
            session_actualizada = session_service.updateSession(
                session_id=data.session_id, 
                messageLocal=respuesta_string, 
                participantLocal='bot'
            )

            resultado = convert_objectid({
                "session_id": data.session_id,
                "respuesta": respuesta_string,
                "user": user.to_dict(),
                "session": session_actualizada
            })
            
            print("Conversación continuada exitosamente")
            return resultado

        except Exception as e:
            error_msg = f"Error in continue_chat_chain: {e}"
            print(f"{error_msg}")
            return {"error": str(e)}