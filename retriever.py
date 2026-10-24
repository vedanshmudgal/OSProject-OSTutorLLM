import math
import re
from collections import Counter

STOP = set("""a an the is are was were be been of to in on for and or by with as at from that this
these those it its what which who how why when does do did can could should would will explain
define describe difference between give me tell about please""".split())

SYNONYMS = {
    "rr": "round robin", "fcfs": "first come first served", "sjf": "shortest job first",
    "srtf": "shortest remaining time first", "pcb": "process control block",
    "tlb": "translation lookaside buffer", "ipc": "inter process communication",
    "mlfq": "multilevel feedback queue", "lru": "least recently used", "cs": "critical section",
    "dma": "direct memory access", "cfs": "completely fair scheduler", "eat": "effective access time",
}


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    out = []
    for w in words:
        out.append(w)
        if w in SYNONYMS:
            out.extend(SYNONYMS[w].split())
    return [w for w in out if w not in STOP]


def doc_text(chunk, with_headers=True):
    if with_headers and chunk.get("section"):
        return f"{chunk['topic']}. {chunk['section']}. {chunk['section']}. {chunk['text']}"
    return chunk["text"]


def ngrams(tokens):
    return tokens + [f"{a} {b}" for a, b in zip(tokens, tokens[1:])]


def top_k(scores, k):
    return sorted(range(len(scores)), key=lambda i: -scores[i])[:k]


class TfidfRetriever:
    name = "tfidf"

    def __init__(self, chunks, with_headers=True):
        self.chunks = chunks
        docs = [Counter(ngrams(tokenize(doc_text(c, with_headers)))) for c in chunks]
        n = len(docs)
        df = Counter(t for d in docs for t in d)
        self.idf = {t: math.log((1 + n) / (1 + f)) + 1 for t, f in df.items()}
        self.vocab = {t for t in self.idf if " " not in t}
        self.vectors = [self._vector(d) for d in docs]

    def _vector(self, counts):
        v = {t: (1 + math.log(c)) * self.idf[t] for t, c in counts.items() if t in self.idf}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {t: x / norm for t, x in v.items()}

    def coverage(self, query):
        toks = tokenize(query)
        return sum(t in self.vocab for t in toks) / max(1, len(toks))

    def scores(self, query):
        q = self._vector(Counter(ngrams(tokenize(query))))
        return [sum(w * d.get(t, 0.0) for t, w in q.items()) for d in self.vectors]

    def search(self, query, k=4):
        s = self.scores(query)
        return [(self.chunks[i], float(s[i])) for i in top_k(s, k)]


class BM25Retriever:
    name = "bm25"

    def __init__(self, chunks, with_headers=True, k1=1.5, b=0.75, epsilon=0.25):
        self.chunks = chunks
        self.k1, self.b = k1, b
        self.docs = [Counter(tokenize(doc_text(c, with_headers))) for c in chunks]
        self.lens = [sum(d.values()) for d in self.docs]
        self.avgdl = sum(self.lens) / max(1, len(self.lens))
        n = len(self.docs)
        df = Counter(t for d in self.docs for t in d)
        idf = {t: math.log(n - f + 0.5) - math.log(f + 0.5) for t, f in df.items()}
        floor = epsilon * sum(idf.values()) / max(1, len(idf))
        self.idf = {t: (v if v >= 0 else floor) for t, v in idf.items()}

    def scores(self, query):
        q = tokenize(query)
        out = []
        for d, dl in zip(self.docs, self.lens):
            s = 0.0
            for t in q:
                f = d.get(t, 0)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
            out.append(s)
        return out

    def search(self, query, k=4):
        s = self.scores(query)
        idx = top_k(s, k)
        top = s[idx[0]] if idx and s[idx[0]] > 0 else 1.0
        return [(self.chunks[i], float(s[i] / top)) for i in idx]


class HybridRetriever:
    name = "hybrid"

    def __init__(self, chunks, with_headers=True, rrf_k=60):
        self.chunks = chunks
        self.parts = [TfidfRetriever(chunks, with_headers), BM25Retriever(chunks, with_headers)]
        self.tfidf = self.parts[0]
        self.rrf_k = rrf_k

    def search(self, query, k=4):
        fused = [0.0] * len(self.chunks)
        for p in self.parts:
            for rank, i in enumerate(top_k(p.scores(query), len(self.chunks))):
                fused[i] += 1.0 / (self.rrf_k + rank + 1)
        cos = self.tfidf.scores(query)
        return [(self.chunks[i], float(cos[i])) for i in top_k(fused, k)]


def build(kind, chunks, with_headers=True):
    kinds = {"tfidf": TfidfRetriever, "bm25": BM25Retriever, "hybrid": HybridRetriever}
    return kinds[kind](chunks, with_headers=with_headers)