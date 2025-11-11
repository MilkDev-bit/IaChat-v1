from fastapi import FastAPI
from routes import UserRoute, SessionRoute, AIRoute
from aiFlow_service.initChat_service import InitChatService
from services import UserService, SessionService
from aiFlow_service.continuosChat_service import ContinuousChatService
from database import ConnectionMongoStandard

import sys
print("Python version:", sys.version)
print("Checking critical imports...")

try:
    from langchain.agents import AgentExecutor, create_tool_calling_agent
    print("create_tool_calling_agent - OK")
except ImportError as e:
    print(f"create_tool_calling_agent - FAIL: {e}")

try:
    from langchain.agents import create_react_agent
    print("create_react_agent - OK")
except ImportError as e:
    print(f"create_react_agent - FAIL: {e}")

try:
    from langchain_core.tools import BaseTool
    print("BaseTool - OK")
except ImportError as e:
    print(f"BaseTool - FAIL: {e}")

print("Starting FastAPI...")

db_connection = ConnectionMongoStandard()

app = FastAPI(title="Sistema de Chat con Agentes IA", version="1.0.0")

user_service = UserService()
session_service = SessionService()
init_chat_service = InitChatService()
continuous_chat_service = ContinuousChatService()

user_route = UserRoute(user_service)
session_route = SessionRoute(session_service)
ai_route = AIRoute(user_service, session_service, init_chat_service, continuous_chat_service)

app.include_router(user_route.router, prefix="/api/v1", tags=["Users"])
app.include_router(session_route.router, prefix="/api/v1", tags=["Sessions"])
app.include_router(ai_route.router, prefix="/api/v1", tags=["AI Chat"])

@app.get("/")
def read_root():
    return {"message": "Sistema de Chat con Agentes IA funcionando correctamente"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "AI Model API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)