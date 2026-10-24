import argparse
import json
import statistics
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import preprocess
import retriever

ROOT = Path(__file__).parent
RES = ROOT / "results"
SERIES = ["#2a78d6", "#eb6834", "#1baf7a"]
INK, MUTED, GRID = "#1d2321", "#68706c", "#e6e1d6"

CONFIGS = [
    ("naive_tfidf", "No preprocessing\n(TF-IDF)", "naive_chunks.jsonl", "tfidf", False),
    ("tfidf_noheaders", "Cleaned chunks\n(TF-IDF)", "chunks.jsonl", "tfidf", False),
    ("tfidf_clean", "+ section headers\n(TF-IDF)", "chunks.jsonl", "tfidf", True),
    ("bm25_clean", "+ section headers\n(BM25)", "chunks.jsonl", "bm25", True),
    ("hybrid_clean", "+ section headers\n(Hybrid RRF)", "chunks.jsonl", "hybrid", True),
]


def relevant(chunk, key):
    return key in chunk["text"].lower()


def eval_retrieval(questions):
    out = {}
    for name, _, file, kind, headers in CONFIGS:
        chunks = preprocess.load_chunks(file)
        r = retriever.build(kind, chunks, with_headers=headers)
        h1 = h3 = h5 = rr = 0
        lat, misses = [], []
        for q in questions:
            t = time.perf_counter()
            hits = r.search(q["q"], 5)
            lat.append((time.perf_counter() - t) * 1000)
            rank = next((i for i, (c, _) in enumerate(hits, 1) if relevant(c, q["key"])), None)
            if rank:
                h1 += rank == 1
                h3 += rank <= 3
                h5 += rank <= 5
                rr += 1 / rank
            else:
                misses.append(q["q"])
        n = len(questions)
        out[name] = {"hit@1": round(h1 / n, 3), "hit@3": round(h3 / n, 3), "hit@5": round(h5 / n, 3),
                     "mrr": round(rr / n, 3), "avg_latency_ms": round(statistics.mean(lat), 2),
                     "chunks": len(chunks), "misses_top5": misses}
    return out


def eval_ood(questions, ood):
    chunks = preprocess.load_chunks()
    r = retriever.TfidfRetriever(chunks)
    ind = [float(max(r.scores(q["q"]))) for q in questions]
    out = [float(max(r.scores(q))) for q in ood]
    sweep = []
    for th in np.round(np.arange(0.02, 0.31, 0.02), 2):
        sweep.append({"threshold": float(th),
                      "in_domain_accepted": round(float(sum(s >= th for s in ind)) / len(ind), 3),
                      "ood_rejected": round(float(sum(s < th for s in out)) / len(out), 3)})
    from tutor import COVERAGE_THRESHOLD, OOD_THRESHOLD
    ok = lambda q: float(max(r.scores(q))) >= OOD_THRESHOLD and r.coverage(q) >= COVERAGE_THRESHOLD
    combined = {"in_domain_accepted": round(sum(ok(q["q"]) for q in questions) / len(questions), 3),
                "ood_rejected": round(sum(not ok(q) for q in ood) / len(ood), 3)}
    return {"in_domain_scores": [round(s, 3) for s in ind], "ood_scores": [round(s, 3) for s in out],
            "sweep": sweep, "score_only_at_0.10": next(x for x in sweep if abs(x["threshold"] - 0.10) < 1e-9),
            "score_plus_coverage": combined}


def coverage(answer, keywords):
    a = answer.lower()
    return sum(k.lower() in a for k in keywords) / len(keywords)


def eval_answers_offline(questions):
    from tutor import OSTutor
    t = OSTutor()
    t.client = None
    cov, cite = [], []
    for q in questions:
        res = t.ask(q["q"], session_id="eval", use_rag=True)
        t.reset("eval")
        cov.append(coverage(res["answer"], q["keywords"]))
        cite.append("[S" in res["answer"])
    return {"keyword_coverage": round(statistics.mean(cov), 3),
            "citation_rate": round(sum(cite) / len(cite), 3), "n": len(questions)}


def eval_answers_llm(questions, ood):
    from tutor import OSTutor
    t = OSTutor()
    if not t.client:
        print("GROQ_API_KEY not set, skipping LLM evaluation")
        return None
    res = {}
    for label, use_rag in (("llm_only", False), ("llm_rag", True)):
        cov, cite, lat, fails = [], [], [], 0
        for q in questions:
            r = t.ask(q["q"], session_id="eval", use_rag=use_rag)
            t.reset("eval")
            if r["mode"] != "groq":
                fails += 1
            cov.append(coverage(r["answer"], q["keywords"]))
            cite.append("[S" in r["answer"])
            lat.append(r["latency_ms"]["total"])
            time.sleep(0.5)
        refused = 0
        for q in ood:
            r = t.ask(q, session_id="eval", use_rag=use_rag)
            t.reset("eval")
            refused += any(w in r["answer"].lower() for w in ("operating system", "only help", "os topics"))
            time.sleep(0.5)
        res[label] = {"keyword_coverage": round(statistics.mean(cov), 3),
                      "citation_rate": round(sum(cite) / len(cite), 3),
                      "avg_latency_ms": round(statistics.mean(lat), 1),
                      "p95_latency_ms": round(float(np.percentile(lat, 95)), 1),
                      "ood_refusal_rate": round(refused / len(ood), 3), "api_failures": fails}
        print(label, res[label])
    return res


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def charts(ret, ood):
    names = [c[0] for c in CONFIGS]
    labels = [c[1] for c in CONFIGS]
    metrics = [("hit@1", "Hit@1"), ("hit@3", "Hit@3"), ("mrr", "MRR")]
    fig, ax = plt.subplots(figsize=(8.6, 3.9), dpi=200)
    x = np.arange(len(names))
    w = 0.26
    for i, (m, lab) in enumerate(metrics):
        vals = [ret[n][m] for n in names]
        bars = ax.bar(x + (i - 1) * w, vals, w - 0.03, color=SERIES[i], label=lab)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.012, f"{v:.2f}", ha="center", fontsize=7, color=INK)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Score (0 to 1)", color=MUTED, fontsize=9)
    ax.set_title("Retrieval quality on 48 OS questions", loc="left", fontsize=11, color=INK)
    style(ax)
    ax.legend(frameon=False, fontsize=8, ncol=3, loc="lower right", bbox_to_anchor=(1.0, 1.0))
    fig.tight_layout()
    fig.savefig(RES / "retrieval_metrics.png")
    plt.close(fig)

    sw = ood["sweep"]
    fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=200)
    th = [s["threshold"] for s in sw]
    ax.plot(th, [s["in_domain_accepted"] for s in sw], color=SERIES[0], lw=2, marker="o", ms=4,
            label="OS questions accepted")
    ax.plot(th, [s["ood_rejected"] for s in sw], color=SERIES[1], lw=2, marker="s", ms=4,
            label="Off-topic questions rejected")
    ax.axvline(0.10, color=MUTED, lw=1, ls="--")
    ax.text(0.105, 0.05, "chosen threshold 0.10", fontsize=8, color=MUTED)
    ax.set_xlabel("Similarity threshold (top TF-IDF score)", color=MUTED, fontsize=9)
    ax.set_ylabel("Rate", color=MUTED, fontsize=9)
    ax.set_ylim(0, 1.05)
    ax.set_title("Off-topic guard: threshold trade-off", loc="left", fontsize=11, color=INK)
    style(ax)
    ax.legend(frameon=False, fontsize=8, loc="center right")
    fig.tight_layout()
    fig.savefig(RES / "ood_threshold.png")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", action="store_true", help="also evaluate Groq answers (needs GROQ_API_KEY)")
    args = ap.parse_args()
    RES.mkdir(exist_ok=True)
    preprocess.run(verbose=False)
    data = json.loads((ROOT / "eval" / "questions.json").read_text())
    qs, ood = data["in_domain"], data["out_of_domain"]
    prev = json.loads((RES / "metrics.json").read_text()) if (RES / "metrics.json").exists() else {}
    metrics = {"n_questions": len(qs), "n_ood": len(ood),
               "retrieval": eval_retrieval(qs), "ood": eval_ood(qs, ood),
               "answers_offline": eval_answers_offline(qs)}
    metrics["answers_llm"] = eval_answers_llm(qs, ood) if args.llm else prev.get("answers_llm")
    (RES / "metrics.json").write_text(json.dumps(metrics, indent=2))
    charts(metrics["retrieval"], metrics["ood"])
    print(f"{'config':18}{'hit@1':>8}{'hit@3':>8}{'hit@5':>8}{'mrr':>8}{'ms':>8}")
    for k, v in metrics["retrieval"].items():
        print(f"{k:18}{v['hit@1']:8.3f}{v['hit@3']:8.3f}{v['hit@5']:8.3f}{v['mrr']:8.3f}{v['avg_latency_ms']:8.2f}")
    print("OOD score-only @0.10:", metrics["ood"]["score_only_at_0.10"])
    print("OOD score+coverage:", metrics["ood"]["score_plus_coverage"])
    print("Offline answers:", metrics["answers_offline"])
    if metrics["answers_llm"]:
        print("LLM answers:", metrics["answers_llm"])


if __name__ == "__main__":
    main()
