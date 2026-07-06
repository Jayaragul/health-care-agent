"""Healthcare AI Assistant - Main Application"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import uvicorn
import config
from harness import router

# FastAPI app
app = FastAPI(
    title="Healthcare AI Assistant",
    description="An AI-powered healthcare information assistant with guardrails",
    version="1.0.0"
)


# Request/Response models
class ChatRequest(BaseModel):
    message: str
    user_id: Optional[str] = "default"


class ChatResponse(BaseModel):
    response: str
    user_id: str


@app.get("/")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Healthcare AI Assistant",
        "version": "1.0.0"
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Chat endpoint - process user message through AI harness
    """
    try:
        if not request.message or len(request.message.strip()) == 0:
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        # Route message through AI harness
        response = router.route(request.message)
        
        return ChatResponse(
            response=response,
            user_id=request.user_id
        )
    
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/skills")
def list_skills():
    """List available skills"""
    from skills import skill_registry
    return {
        "available_skills": skill_registry.list_skills()
    }


@app.get("/config")
def get_config():
    """Get current configuration"""
    return {
        "llm_provider": config.LLM_PROVIDER,
        "default_model": config.MODEL_ROUTING["default"],
        "enable_guardrails": config.ENABLE_GUARDRAILS,
        "enable_memory": config.ENABLE_MEMORY,
        "max_tokens": config.MAX_TOKENS,
        "temperature": config.TEMPERATURE,
    }


@app.post("/clear-memory")
def clear_memory(user_id: Optional[str] = "default"):
    """Clear conversation memory for a user"""
    from memory import ConversationMemory
    mem = ConversationMemory(user_id)
    mem.clear()
    return {"status": "memory cleared", "user_id": user_id}


# CLI Interface for testing
def cli_chat():
    """Command-line interface for testing"""
    print("\n" + "="*60)
    print("Healthcare AI Assistant - CLI")
    print("="*60)
    print("\nType your health questions or 'quit' to exit")
    print("-"*60)
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ["quit", "exit", "q"]:
                print("Goodbye!")
                break
            
            if not user_input:
                continue
            
            print("\nAssistant: ", end="", flush=True)
            response = router.route(user_input)
            print(response)
        
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "cli":
        # Run CLI mode
        cli_chat()
    else:
        # Run API server
        print(f"\n🏥 Starting Healthcare AI Assistant...")
        print(f"📍 Provider: {config.LLM_PROVIDER}")
        print(f"🤖 Model: {config.MODEL_ROUTING['default']}")
        print(f"🛡️  Guardrails: {'ON' if config.ENABLE_GUARDRAILS else 'OFF'}")
        print(f"💾 Memory: {'ON' if config.ENABLE_MEMORY else 'OFF'}")
        
        uvicorn.run(
            app,
            host=config.API_HOST,
            port=config.API_PORT,
            log_level="info" if config.DEBUG else "warning"
        )