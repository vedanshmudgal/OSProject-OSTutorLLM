# OSTutorLLM

Operating Systems tutor chatbot: FastAPI backend, Groq API (Qwen 3.6 27B) and a RAG layer over OS course material.

## Setup

1. Install Python 3.10+.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and paste your Groq key (free key from console.groq.com).
   Without a key the app still runs in **offline mode** (answers are extracted from the notes).
4. Windows: double-click `run.bat`. Linux/Mac: `bash run.sh`.
5. Open http://localhost:8000

## Pipeline

| Step | Command | Output |
|---|---|---|
| Preprocess dataset | `python preprocess.py` | `data/processed/chunks.jsonl`, `stats.json` |
| Evaluate retrieval | `python evaluate.py` | `results/metrics.json`, charts |
| Evaluate LLM answers (needs key) | `python evaluate.py --llm` | adds RAG vs no-RAG answer metrics |
| Run app | `python -m uvicorn app:app --port 8000` | web UI + API |
| API docs | http://localhost:8000/docs | Swagger UI |

## Files

- `data/raw/` – source material by type (textbook notes, faculty PDF, transcript, viva, papers, lab, Linux)
- `preprocess.py` – extraction, cleaning, section split, chunking, metadata, dedup
- `retriever.py` – TF-IDF, BM25, Hybrid (reciprocal rank fusion), optional dense BGE
- `tutor.py` – RAG + Groq call, conversation memory, off-topic guard, offline fallback
- `app.py` – FastAPI endpoints `/ask /reset /retrieve /models /stats /viva /health`
- `static/index.html` – chat UI with source panel
- `evaluate.py`, `eval/questions.json` – 48 OS questions + 10 off-topic questions

## Adding your own material

Drop `.pdf`, `.md` or `.txt` files into a folder under `data/raw/` and run `python preprocess.py`, then restart the server.

## Rebuilding the report

After `python evaluate.py --llm`, run `npm install docx` once, then `node report/build_report.js` to regenerate `report/OSTutorLLM_Report.docx` with the new numbers (the LLM answer table is added automatically).
