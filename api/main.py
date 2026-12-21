import json

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from agents.coordinator import run_coordinator
from database.memory import save_conversation, get_conversation_history


app = FastAPI(
    title="TaskPilot AI",
    description="Multi-Agent AI Automation System",
    version="1.0.0"
)

app.mount("/static", StaticFiles(directory="static"), name="static")


class AgentRequest(BaseModel):
    request: str


@app.get("/")
def home():
    return FileResponse("templates/index.html")


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/run")
def run_task(data: AgentRequest):
    result = run_coordinator(data.request)

    save_conversation(
        data.request,
        json.dumps(result, ensure_ascii=False),
        result.get("selected_agent", "unknown")
    )

    return result

@app.get("/history")
def get_history():
    history = get_conversation_history()
    return {"history": history}
