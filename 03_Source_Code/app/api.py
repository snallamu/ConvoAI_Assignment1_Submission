"""MODULE 4d - REST API + Vue 3 web UI.   Run:  uvicorn app.api:app --reload
   UI at http://127.0.0.1:8000/ui/   |   Swagger at /docs"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .factory import build_manager

app = FastAPI(title="Expense Claim Assistant", version="1.0-phase1")
dm = build_manager()


class ChatIn(BaseModel):
    session_id: str = Field(default="default", max_length=64)
    message: str = Field(default="", max_length=2000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat(body: ChatIn):
    return dm.handle(body.session_id, body.message).to_dict()


@app.post("/reset/{session_id}")
def reset(session_id: str):
    dm.reset(session_id)
    return {"reset": session_id}


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/ui/")


# Vue 3 single-page chat UI (static files, no build step; Vue is bundled in static/vendor)
app.mount("/ui", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="ui")
