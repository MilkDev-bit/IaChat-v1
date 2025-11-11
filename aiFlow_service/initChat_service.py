from mongoengine import connect, disconnect
from services import UserService, SessionService
from langchain_ollama import OllamaLLM
from utils import convert_objectid
from ai_utils import ConnectionModelStandard
from ai_utils.AgentBuilder import crear_agente_executor, formatear_historial_chat 

class InitChatService:
    
    def __init__(self):
        self.connection_model = ConnectionModelStandard()
        self.llm = self.connection_model.get_llm()

    def initial_chat_chain(
        self,
        user_id: str,
        text: str,
        session_id: str = None,
        user_service: UserService = None,
        session_service: SessionService = None
    ):
        try:
            print(f"Iniciando chat chain para usuario: {user_id}")
            
            user = user_service.get_user_by_id_object(user_id)
            if not user:
                raise ValueError("User not found")
            
            user_role = user.role
            print(f"Rol del usuario: {user_role}")

            if session_id:
                session = session_service.get_session_by_id(session_id)
                if not session: 
                    raise ValueError("Session not found")
                print(f"Usando sesión existente: {session_id}")
            else:
                session = session_service.create_session(user_id, messageLocal=text)
                session_id = session["_id"]
                print(f"Nueva sesión creada: {session_id}")

            messages = session.get('messages', [])
            print(f"Mensajes en sesión: {len(messages)}")

            historial_chat = formatear_historial_chat(messages)

            print(f"Creando agente para rol: {user_role}")
            agente_executor = crear_agente_executor(self.llm, user_role)

            print("Invocando agente...")
            respuesta_agente = agente_executor.invoke({
                "input": text,
                "chat_history": historial_chat,
                "user_id": str(user_id)
            })
            
            respuesta_string = respuesta_agente["output"]
            print(f"Respuesta del agente: {respuesta_string[:100]}...")

            print("Guardando respuesta del bot...")
            session_actualizada = session_service.updateSession(
                session_id=session_id, 
                messageLocal=respuesta_string, 
                participantLocal='bot'
            )

            resultado = convert_objectid({
                "session_id": session_id,
                "respuesta": respuesta_string,
                "user": user.to_dict(),
                "session": session_actualizada,
            })
            
            print("Chat chain completado exitosamente")
            return resultado
            
        except Exception as e:
            error_msg = f"Error in initial_chat_chain: {e}"
            print(f"{error_msg}")
            return {"error": str(e)}