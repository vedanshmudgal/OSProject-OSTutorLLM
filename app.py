import json
import random
import re
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from tutor import MODEL, OSTutor

ROOT = Path(__file__).parent
app = FastAPI(title="OSTutorLLM", version="2.0")
tutor = OSTutor()

VIVA = []
for c in tutor.chunks:
    if c["source_type"] == "viva_questions":
        for q, a in re.findall(r"Q: (.*?) A: (.*?)(?= Q:|$)", c["text"]):
            VIVA.append({"topic": c["section"].replace("Viva: ", ""), "question": q, "answer": a})


class AskRequest(BaseModel):
    question: str
    session_id: str = "default"
    use_rag: bool = True
    top_k: int = 4
    retriever: str = "hybrid"


class ResetRequest(BaseModel):
    session_id: str = "default"


@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/health")
def health():
    return {"status": "ok", "mode": tutor.mode, "model": MODEL, "chunks": len(tutor.chunks)}


@app.post("/ask")
def ask(req: AskRequest):
    if not req.question.strip():
        raise HTTPException(400, "Question is empty")
    if req.retriever not in {"tfidf", "bm25", "hybrid"}:
        raise HTTPException(400, "retriever must be tfidf, bm25 or hybrid")
    return tutor.ask(req.question.strip(), req.session_id, req.use_rag, max(1, min(req.top_k, 8)),
                     req.retriever)


@app.post("/reset")
def reset(req: ResetRequest):
    tutor.reset(req.session_id)
    return {"status": "conversation cleared"}


@app.get("/retrieve")
def retrieve(q: str, k: int = 4, retriever: str = "hybrid"):
    return [{"id": c["id"], "section": c["section"], "source": c["source"], "score": round(s, 3),
             "text": c["text"]} for c, s in tutor.retrieve(q, k, retriever)]


@app.get("/models")
def models():
    try:
        return {"mode": tutor.mode, "models": tutor.list_models()}
    except Exception as e:
        raise HTTPException(502, f"Could not reach Groq: {e}")


@app.get("/stats")
def stats():
    p = ROOT / "data" / "processed" / "stats.json"
    m = ROOT / "results" / "metrics.json"
    return {"dataset": json.loads(p.read_text()) if p.exists() else {},
            "metrics": json.loads(m.read_text()) if m.exists() else {}}


@app.get("/viva")
def viva(topic: str = ""):
    pool = [v for v in VIVA if topic.lower() in v["topic"].lower()] or VIVA
    return random.choice(pool)
