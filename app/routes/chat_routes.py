from fastapi import APIRouter
from pydantic import BaseModel
from app.agents.onboarding_graph import get_chat_engine

chat_router = APIRouter()

class ChatRequest(BaseModel):
    message: str

# Load the vector database into memory when the server starts
try:
    print("Building Vector Database for Chatbot...")
    chat_system = get_chat_engine()
    print("Vector Database built successfully!")
except Exception as e:
    print(f"Warning: RAG engine failed to build. Error: {e}")
    chat_system = None

@chat_router.post("/chat")
async def chat_endpoint(request: ChatRequest):
    if not chat_system:
        return {"reply": "System Error: Knowledge base not initialized."}
    
    try:
        # LCEL takes the raw string and returns a raw string. Much cleaner!
        response = chat_system.invoke(request.message)
        return {"reply": response}
        
    except Exception as e:
        return {"reply": f"Backend Error: {str(e)}"}