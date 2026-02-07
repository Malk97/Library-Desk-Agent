# server/rest_endpoints.py
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from .agents import run_hybrid_agent
from pydantic import BaseModel
import traceback
import uvicorn
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Library Desk Agent API")

# Add CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    session_id: str  # ← ADDED: Session ID for tracking

class ChatResponse(BaseModel):
    reply: str

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        logger.info(f"Received message: {req.message} (session: {req.session_id})")
        
        # Pass session_id to agent ← CHANGED THIS LINE
        reply = run_hybrid_agent(req.message, session_id=req.session_id)
        
        logger.info(f"Generated reply: {reply}")
        return {"reply": reply}
    except Exception as e:
        # Log the full error with traceback
        logger.error(f"Error processing request: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/")
def root():
    return {"message": "Library Desk Agent API is running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(
        "server.rest_endpoints:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )