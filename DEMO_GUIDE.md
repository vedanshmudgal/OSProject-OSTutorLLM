# Demo Guide (about 8 minutes)

## Before the lab
- Run `pip install -r requirements.txt` at home, put your Groq key in `.env`.
- Run `python evaluate.py --llm` once with internet so LLM metrics are filled in `results/metrics.json`.
- Keep three windows ready: VS Code (project open), a terminal, the browser.
- If lab Wi-Fi fails, the app still works in offline mode. Say: "This is the fallback path, answers come straight from the retrieved notes."

## 1. Dataset (1 min)
Open `data/raw/` in VS Code and show the 7 folders.
Say: "Our knowledge base has 13 documents of 7 types from the case study: textbook notes, a faculty PDF, a lecture transcript, viva questions, previous papers, lab solutions and Linux manuals."
Open `lecture_scheduling_transcript.txt` to show it is messy (timestamps, "um", "uh").

## 2. Preprocessing (1 min)
Terminal: `python preprocess.py`
Point at the printed stats: 6106 raw words → 5881 clean words, 45 noise items removed, 1 duplicate removed, 85 chunks.
Open `data/processed/chunks.jsonl` and show one chunk: it has source, topic, section and text.
Say: "Every chunk keeps its source, so the tutor can cite where an answer came from."

## 3. Code walkthrough (1.5 min)
Show in order, one sentence each:
- `retriever.py` – TF-IDF and BM25 search, combined with rank fusion.
- `tutor.py` → `ask()` – retrieve top 4 chunks, off-topic check, send notes + history to Groq Qwen, strip `<think>` tags, fall back to notes if the API fails.
- `app.py` – FastAPI endpoints. Open http://localhost:8000/docs to show Swagger.

## 4. Live demo (3 min)
Start: `python -m uvicorn app:app --port 8000`, open http://localhost:8000. Point at the green "Live" pill.

Ask these in order:
1. `Explain Banker's algorithm` → click an [S1] tag; the source card highlights on the right.
2. `what is its time complexity` → follow-up works because of conversation memory.
3. `Who won the 2011 cricket world cup?` → refused, out-of-domain.
4. (Needs the Groq key) Untick **RAG**, ask `What is the convoy effect?` → answer has no citations. Tick RAG again, ask the same → answer cites the notes. Say: "This is the difference RAG makes: answers are traceable."
5. Click **Viva question** → **Show answer**.
6. Click **Reset chat** → memory cleared.

## 5. Metrics (1 min)
Terminal: `python evaluate.py` (takes a few seconds) and open `results/retrieval_metrics.png`.
Say: "Preprocessing plus section headers raised Hit@1 from 0.75 to 0.85 and MRR from 0.86 to 0.92. The off-topic guard rejects all 10 off-topic questions while accepting all 48 OS questions."

## 6. What went wrong / improvements (30 s)
Use the report's last two sections. Key line: "Our test set is small and written by us, so Hit@3 is 1.0 for every setup; a bigger held-out set and dense embeddings are the next step."

## Likely faculty questions
- **Why not a vector database?** With 85 chunks TF-IDF/BM25 search takes about 2 ms. Dense BGE + FAISS is coded as an option in `retriever.py` and is the planned upgrade when the dataset grows.
- **Why Groq?** Free tier, very fast inference for a 27B model, no GPU needed on our side.
- **How do you stop hallucination?** Answers are built from retrieved notes with [S] citations, the prompt tells the model to say when notes do not cover a question, and off-topic questions are blocked before the LLM call.
- **What is MRR?** Average of 1/rank of the first correct chunk. 1.0 means the right chunk is always first.
- **Why did you not fine-tune?** Fine-tuning needs thousands of Q&A pairs; RAG gives grounding now and lets us update content by just adding files.
