import os
import re
import time

import preprocess
import retriever

_env = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
if os.path.exists(_env):
    for _line in open(_env, encoding="utf-8"):
        if "=" in _line and not _line.strip().startswith("#"):
            _k, _v = _line.strip().split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip().strip('"'))

MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3.6-27b")
MAX_HISTORY_TURNS = 6
OOD_THRESHOLD = float(os.getenv("OOD_THRESHOLD", "0.10"))
COVERAGE_THRESHOLD = float(os.getenv("COVERAGE_THRESHOLD", "0.65"))

SYSTEM_PROMPT = """You are OSTutorLLM, a friendly tutor for an undergraduate Operating Systems course.
Rules:
- Only answer Operating Systems questions (processes, threads, scheduling, synchronization, deadlocks,
  memory, virtual memory, file systems, disk, I/O, protection, Linux commands, OS lab programs).
  For anything else, politely say you only help with Operating Systems.
- When course notes are given, base the answer on them and cite them like [S1], [S2].
  If the notes do not cover the question, say so and answer from general OS knowledge.
- Explain simply first, then add exam-relevant detail (formulas, steps, examples).
- Keep answers under 250 words unless the student asks for more."""


class OSTutor:
    def __init__(self, retriever_kind="hybrid"):
        self.chunks = preprocess.load_chunks()
        self.retrievers = {}
        self.retriever_kind = retriever_kind
        self.sessions = {}
        self.last_topic = {}
        self.client = None
        key = os.getenv("GROQ_API_KEY")
        if key:
            from groq import Groq
            self.client = Groq(api_key=key)

    @property
    def mode(self):
        return "groq" if self.client else "offline"

    def get_retriever(self, kind=None):
        kind = kind or self.retriever_kind
        if kind not in self.retrievers:
            self.retrievers[kind] = retriever.build(kind, self.chunks)
        return self.retrievers[kind]

    def retrieve(self, question, k=4, kind=None):
        return self.get_retriever(kind).search(question, k)

    def reset(self, session_id="default"):
        self.sessions.pop(session_id, None)
        self.last_topic.pop(session_id, None)

    def list_models(self):
        if not self.client:
            return []
        return sorted(m.id for m in self.client.models.list().data)

    def _context_block(self, hits):
        parts = []
        for i, (c, _) in enumerate(hits, 1):
            parts.append(f"[S{i}] ({c['topic']} > {c['section']} | {c['source']})\n{c['text']}")
        return "\n\n".join(parts)

    def _extractive_answer(self, question, hits):
        q = set(retriever.tokenize(question))
        scored = []
        for n, (c, _) in enumerate(hits, 1):
            for pos, s in enumerate(preprocess.sentences(c["text"])):
                if s.endswith("?") or s.startswith("Q"):
                    s = s.split(" A: ", 1)[-1] if " A: " in s else ""
                if len(s.split()) < 5:
                    continue
                overlap = len(q & set(retriever.tokenize(s)))
                if overlap:
                    scored.append((overlap - 0.01 * pos - 0.05 * n, n, s))
        scored.sort(reverse=True)
        best = scored[:4]
        if not best:
            return "I could not find this in the course notes."
        return " ".join(f"{s} [S{n}]" for _, n, s in best)

    def ask(self, question, session_id="default", use_rag=True, top_k=4, kind=None):
        t0 = time.perf_counter()
        history = self.sessions.setdefault(session_id, [])
        hits, top_score, cov, query = [], 0.0, 1.0, question
        in_domain = True
        if use_rag:
            tf = self.get_retriever("tfidf")
            top_score, cov = float(max(tf.scores(question))), tf.coverage(question)
            in_domain = top_score >= OOD_THRESHOLD and cov >= COVERAGE_THRESHOLD
            last = self.last_topic.get(session_id)
            n_tokens = len(retriever.tokenize(question))
            if last and (n_tokens <= 2 or (not in_domain and len(question.split()) < 8 and cov >= 0.5)):
                query = last + " " + question
                top_score = float(max(tf.scores(query)))
                in_domain = top_score >= OOD_THRESHOLD
            if in_domain:
                hits = self.retrieve(query, top_k, kind)
                if query == question:
                    self.last_topic[session_id] = question
        t_ret = time.perf_counter() - t0
        context_hits = hits if in_domain else []

        if self.client:
            user_msg = question
            if context_hits:
                user_msg = f"Course notes:\n{self._context_block(context_hits)}\n\nStudent question: {question}"
            elif use_rag:
                user_msg = f"(No matching course notes were found.)\nStudent question: {question}"
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            messages += history[-2 * MAX_HISTORY_TURNS:]
            messages.append({"role": "user", "content": user_msg})
            try:
                resp = self.client.chat.completions.create(model=MODEL, messages=messages,
                                                           temperature=0.3, max_tokens=1024)
                answer = resp.choices[0].message.content or ""
                answer = re.sub(r"<think>.*?</think>", "", answer, flags=re.S).strip()
                mode = "groq"
            except Exception as e:
                answer = (f"LLM request failed ({type(e).__name__}: {e}). Showing answer from notes instead.\n\n"
                          + self._extractive_answer(question, context_hits))
                mode = "offline-fallback"
        else:
            mode = "offline"
            if use_rag and not in_domain:
                answer = "I am an Operating Systems tutor, so I can only help with OS topics. Try asking about scheduling, deadlocks, paging and so on."
            elif not use_rag:
                answer = "Offline mode needs RAG turned on, because answers come straight from the course notes."
            else:
                answer = self._extractive_answer(query, context_hits)

        history.append({"role": "user", "content": question})
        history.append({"role": "assistant", "content": answer})
        del history[:-2 * MAX_HISTORY_TURNS]
        return {
            "answer": answer,
            "mode": mode,
            "in_domain": in_domain,
            "top_score": round(top_score, 3),
        "vocab_coverage": round(cov, 2),
            "sources": [{"tag": f"S{i}", "id": c["id"], "topic": c["topic"], "section": c["section"],
                         "source": c["source"], "score": round(s, 3), "text": c["text"]}
                        for i, (c, s) in enumerate(context_hits, 1)],
            "latency_ms": {"retrieval": round(t_ret * 1000, 1),
                           "total": round((time.perf_counter() - t0) * 1000, 1)},
            "history_turns": len(history) // 2,
        }
