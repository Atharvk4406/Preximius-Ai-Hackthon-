import os
import time
from typing import Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Header
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from backend.config import Config
from backend.agent import OmniAgent, TOOL_MAP
from backend.tools import (
    calculate, get_weather, analyze_text,
    get_github_repo, rag_query, ml_ensemble_predict, evaluate_logic
)

app = FastAPI(
    title="OmniAgent AI — Hybrid LLM + RAG + ML Ensemble Edition",
    description="Tool-calling AI Agent with RAG, ML Ensemble Classifier, Symbolic Logic Engine, ReAct trace visualizer and multi-theme Web UI",
    version="2.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instantiate Agent
agent = OmniAgent()


# Request Models
class ChatRequest(BaseModel):
    prompt: str
    api_key: Optional[str] = None


class ToolExecutionRequest(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]


class KeyConfigRequest(BaseModel):
    api_key: str


# Endpoints
@app.get("/api/health")
def health_check():
    return {
        "status": "online",
        "agent": "OmniAgent AI (Hybrid LLM + RAG + ML Ensemble + Logic Engine)",
        "api_key_configured": bool(Config.get_api_key()),
        "registered_tools": len(TOOL_MAP)
    }


@app.get("/api/config")
def get_config_status():
    key = Config.get_api_key()
    masked_key = f"{key[:4]}...{key[-4:]}" if len(key) > 8 else ("Configured" if key else "Not Set")
    return {
        "api_key_configured": bool(key),
        "masked_key": masked_key,
        "default_model": Config.DEFAULT_MODEL
    }


@app.post("/api/config/key")
def update_api_key(req: KeyConfigRequest):
    key = req.api_key.strip()
    if not key:
        raise HTTPException(status_code=400, detail="API Key cannot be empty.")
    
    Config.set_api_key(key)
    agent.api_key = key
    return {
        "message": "API Key updated successfully!",
        "api_key_configured": True,
        "masked_key": f"{key[:4]}...{key[-4:]}" if len(key) > 8 else "Configured"
    }


@app.post("/api/chat")
def chat_endpoint(req: ChatRequest, x_api_key: Optional[str] = Header(None)):
    if not req.prompt or not req.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty.")

    api_key_to_use = req.api_key or x_api_key or Config.get_api_key()
    result = agent.execute_prompt(req.prompt.strip(), api_key_override=api_key_to_use)
    return result


@app.get("/api/tools")
def list_tools():
    """
    Returns list of all available tools and their metadata.
    """
    tools_list = [
        {
            "id": "calculator",
            "name": "calculate",
            "category": "Core (Local Safe Logic)",
            "description": "Safe math expression solver (+, -, *, /, %, sqrt, pow, sin, cos, factorial, % of).",
            "params": {"expression": "string"}
        },
        {
            "id": "weather",
            "name": "get_weather",
            "category": "Core (Live Weather API)",
            "description": "Real-time weather lookup via Open-Meteo Geocoding & Weather forecast for any city.",
            "params": {"city_name": "string"}
        },
        {
            "id": "currency",
            "name": "convert_currency",
            "category": "Core (Live Currency API)",
            "description": "Real-time exchange rate calculation between global currencies (USD, EUR, INR, GBP, JPY, CAD, etc.).",
            "params": {"amount": "number", "from_currency": "string", "to_currency": "string"}
        },
        {
            "id": "wikipedia",
            "name": "get_wikipedia_summary",
            "category": "Core (Knowledge Lookup)",
            "description": "Real-time Wikipedia summaries for entities, topics, concepts, or historical figures.",
            "params": {"topic": "string"}
        },
        {
            "id": "text_utils",
            "name": "analyze_text",
            "category": "Core (Text Utilities)",
            "description": "Word count, char count, uppercase/lowercase, reverse, text stats.",
            "params": {"text": "string", "operation": "full | uppercase | lowercase | reverse | titlecase"}
        },
        {
            "id": "unit_converter",
            "name": "convert_units",
            "category": "Extension (Unit Converter)",
            "description": "Convert length, weight, and temperature measurements.",
            "params": {"value": "number", "from_unit": "string", "to_unit": "string"}
        },
        {
            "id": "datetime",
            "name": "get_datetime_info",
            "category": "Extension (Timezone Clock)",
            "description": "Current date, time, and timezone information across global cities.",
            "params": {"location_or_tz": "string"}
        },
        {
            "id": "github",
            "name": "get_github_repo",
            "category": "Extension (GitHub API)",
            "description": "GitHub repository stars, language, forks, open issues lookup.",
            "params": {"repo_full_name": "string (e.g. 'torvalds/linux')"}
        },
        {
            "id": "todo",
            "name": "manage_todo",
            "category": "Extension (Task Manager)",
            "description": "In-memory To-Do list management (add, list, complete, delete).",
            "params": {"action": "add | list | complete | delete", "task_text": "string", "task_id": "integer"}
        },
        {
            "id": "math_extended",
            "name": "check_prime_fibonacci",
            "category": "Extension (Math Advanced)",
            "description": "Prime number verification and Fibonacci sequence generation.",
            "params": {"operation": "check_prime | fibonacci_sequence | fibonacci_nth", "number": "integer"}
        },
        {
            "id": "trivia",
            "name": "get_random_joke_or_trivia",
            "category": "Extension (Jokes & Trivia)",
            "description": "Random programming and tech jokes with punchlines.",
            "params": {"category": "joke | trivia"}
        },
        {
            "id": "rag",
            "name": "rag_query",
            "category": "Advanced (RAG Vector Store)",
            "description": "Retrieval-Augmented Generation using TF-IDF vector search & Cosine Similarity over curated document store.",
            "params": {"query": "string", "top_k": "integer (default 3)"}
        },
        {
            "id": "ml_ensemble",
            "name": "ml_ensemble_predict",
            "category": "Advanced (ML Ensemble Classifier)",
            "description": "Ensemble Voting Classifier (Random Forest + Naive Bayes + Logistic Regression) for classification & confidence scoring.",
            "params": {"text_or_features": "string"}
        },
        {
            "id": "logic_engine",
            "name": "evaluate_logic",
            "category": "Advanced (Symbolic Logic Engine)",
            "description": "Forward-chaining rule inference engine for deterministic logic verification.",
            "params": {"facts": "dictionary object (optional)"}
        }
    ]
    return {"total_tools": len(tools_list), "tools": tools_list}


@app.post("/api/tools/execute")
def execute_tool_directly(req: ToolExecutionRequest):
    func = TOOL_MAP.get(req.tool_name)
    if not func:
        raise HTTPException(status_code=404, detail=f"Tool '{req.tool_name}' not found.")

    try:
        start_time = time.time()
        result = func(**req.arguments)
        duration = round(time.time() - start_time, 3)
        return {
            "tool": req.tool_name,
            "arguments": req.arguments,
            "result": result,
            "duration_seconds": duration
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tool execution failed: {str(e)}")


# Serve Frontend static files
frontend_dir = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

    @app.get("/")
    def read_index():
        index_file = os.path.join(frontend_dir, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
        return {"message": "OmniAgent API Online. Frontend index.html not found."}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host=Config.HOST, port=Config.PORT, reload=True)
