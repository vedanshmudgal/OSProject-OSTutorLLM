import hashlib
import json
import re
import sys
from pathlib import Path

from pypdf import PdfReader
import logging
logging.getLogger("pypdf").setLevel(logging.ERROR)

ROOT = Path(__file__).parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

MAX_WORDS = 120
OVERLAP_WORDS = 30
MIN_WORDS = 15

HEADER_RE = re.compile(r"^OS Course Notes - Unit \d+ - Page \d+\s*$", re.M)
TIMESTAMP_RE = re.compile(r"^\[\d{2}:\d{2}:\d{2}\]\s*", re.M)
NOISE_RE = re.compile(r"\[(inaudible|music|noise)\][\s.]*", re.I)
FILLER_RE = re.compile(r"\b(?:um+|uh+|okay so|so yeah)\b[,.]?\s*|\bokay\?\s*|any doubts\? no\? okay\.?\s*", re.I)
REPEAT_RE = re.compile(r"\b(\w+)([ ]+\1\b)+", re.I)
BULLET_RE = re.compile(r"^[\x7f\u2022\u25aa\u25cf\u25e6\u25a0\u25a1\u27a2\u25ba\u25b8\uf0a7\uf0b7\uf0d8\uf0fc\-\u2013*>]+\s*")
PAGE_NO_RE = re.compile(r"^(page\s*)?\d+(\s*(/|of)\s*\d+)?$", re.I)


def read_file(path):
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        return "\f".join((p.extract_text() or "") for p in reader.pages)
    return path.read_text(encoding="utf-8", errors="ignore")


def clean(text, stats):
    stats["headers_removed"] += len(HEADER_RE.findall(text))
    text = HEADER_RE.sub("", text)
    stats["timestamps_removed"] += len(TIMESTAMP_RE.findall(text))
    text = TIMESTAMP_RE.sub("", text)
    text = NOISE_RE.sub("", text)
    stats["fillers_removed"] += len(FILLER_RE.findall(text))
    text = FILLER_RE.sub("", text)
    text = REPEAT_RE.sub(r"\1", text)
    text = text.replace("\u00a0", " ").replace("\t", " ")
    text = re.sub(r"[ ]{2,}", " ", text)
    text = re.sub(r" +([,.?])", r"\1", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def pdf_sections(text, path, stats):
    topic = re.sub(r"^\d+_", "", path.stem).replace("_", " ").replace("-", " ").strip().title()
    pages = []
    for page in text.split("\f"):
        lines = [BULLET_RE.sub("", l.strip()).strip() for l in page.splitlines()]
        pages.append([l for l in lines if l and not PAGE_NO_RE.match(l)])
    counts = {}
    for lines in pages:
        for l in set(lines):
            counts[l] = counts.get(l, 0) + 1
    repeated = {l for l, c in counts.items() if len(pages) >= 3 and c >= max(3, len(pages) // 2)}
    sections, current = [], topic
    for lines in pages:
        kept = [l for l in lines if l not in repeated]
        stats["headers_removed"] += len(lines) - len(kept)
        if not kept:
            continue
        if len(kept[0].split()) <= 12 and not kept[0].endswith("."):
            current, kept = kept[0], kept[1:]
        buf = []
        for i, l in enumerate(kept):
            nxt = kept[i + 1] if i + 1 < len(kept) else ""
            if len(l.split()) <= 7 and not l.endswith((".", ",", ";")) and len(nxt.split()) >= 12:
                if buf:
                    sections.append((topic, current, " ".join(buf)))
                current, buf = l, []
                continue
            buf.append(l if l.endswith((".", "?", "!", ":", ";", ",")) or len(l.split()) >= 12 else l + ".")
        if buf:
            sections.append((topic, current, " ".join(buf)))
    return sections


def split_sections(text, path):
    topic = re.sub(r"^\d+_", "", path.stem).replace("_", " ").title()
    sections, current, buf = [], "Introduction", []
    is_md = path.suffix.lower() == ".md"
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        if is_md and s.startswith("# "):
            topic = s[2:].strip()
            continue
        heading = None
        if is_md and s.startswith("## "):
            heading = s[3:].strip()
        elif not is_md and len(s.split()) <= 7 and not s.endswith((".", "?", ",")) and s[0].isupper():
            heading = s
        if heading:
            if buf:
                sections.append((topic, current, " ".join(buf)))
            current, buf = heading, []
        else:
            buf.append(s)
    if buf:
        sections.append((topic, current, " ".join(buf)))
    if path.parent.name == "lecture_transcripts":
        sections = [(t, "Lecture Transcript", b) for t, _, b in sections]
        merged = " ".join(b for _, _, b in sections)
        sections = [(topic, "Lecture Transcript", merged)] if merged else []
    return sections


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+", text) if s.strip()]


def chunk_section(body):
    sents = sentences(body)
    chunks, cur = [], []
    for s in sents:
        if cur and len(" ".join(cur + [s]).split()) > MAX_WORDS:
            chunks.append(" ".join(cur))
            keep, n = [], 0
            for prev in reversed(cur):
                n += len(prev.split())
                if n > OVERLAP_WORDS:
                    break
                keep.insert(0, prev)
            cur = keep
        cur.append(s)
    if cur:
        chunks.append(" ".join(cur))
    return chunks


def shingles(text, k=5):
    w = re.findall(r"\w+", text.lower())
    return {" ".join(w[i:i + k]) for i in range(max(1, len(w) - k + 1))}


def jaccard(a, b):
    return len(a & b) / max(1, len(a | b))


def naive_chunks():
    out = []
    for path in sorted(RAW.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".md", ".txt", ".pdf"}:
            words = read_file(path).split()
            for i in range(0, len(words), MAX_WORDS):
                out.append({"id": f"naive-{len(out)}", "source": str(path.relative_to(RAW)),
                            "source_type": path.parent.name, "topic": "", "section": "",
                            "text": " ".join(words[i:i + MAX_WORDS])})
    return out


def run(verbose=True):
    OUT.mkdir(parents=True, exist_ok=True)
    stats = {"documents": 0, "raw_words": 0, "clean_words": 0, "headers_removed": 0,
             "timestamps_removed": 0, "fillers_removed": 0, "sections": 0,
             "chunks_before_dedup": 0, "exact_duplicates": 0, "near_duplicates": 0,
             "short_chunks_dropped": 0, "by_source_type": {}}
    chunks, seen_hash, seen_sh = [], set(), []
    for path in sorted(RAW.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt", ".pdf"}:
            continue
        raw = read_file(path)
        if not raw.split():
            print(f"WARNING: no text found in {path.name} (scanned image PDF?) - skipped")
            continue
        stats["documents"] += 1
        stats["raw_words"] += len(raw.split())
        text = clean(raw, stats)
        stats["clean_words"] += len(text.split())
        parts = pdf_sections(text, path, stats) if path.suffix.lower() == ".pdf" else split_sections(text, path)
        for topic, section, body in parts:
            stats["sections"] += 1
            for piece in chunk_section(body):
                stats["chunks_before_dedup"] += 1
                if len(piece.split()) < MIN_WORDS:
                    stats["short_chunks_dropped"] += 1
                    continue
                h = hashlib.md5(re.sub(r"\W+", "", piece.lower()).encode()).hexdigest()
                if h in seen_hash:
                    stats["exact_duplicates"] += 1
                    continue
                sh = shingles(piece)
                if any(jaccard(sh, o) > 0.85 for o in seen_sh):
                    stats["near_duplicates"] += 1
                    continue
                seen_hash.add(h)
                seen_sh.append(sh)
                st = path.parent.name
                stats["by_source_type"][st] = stats["by_source_type"].get(st, 0) + 1
                chunks.append({"id": f"c{len(chunks):03d}", "source": str(path.relative_to(RAW)),
                               "source_type": st, "topic": topic, "section": section,
                               "words": len(piece.split()), "text": piece})
    stats["final_chunks"] = len(chunks)
    stats["avg_chunk_words"] = round(sum(c["words"] for c in chunks) / max(1, len(chunks)), 1)
    with open(OUT / "chunks.jsonl", "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    with open(OUT / "naive_chunks.jsonl", "w", encoding="utf-8") as f:
        for c in naive_chunks():
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    (OUT / "stats.json").write_text(json.dumps(stats, indent=2))
    if verbose:
        print(json.dumps(stats, indent=2))
    return chunks, stats


def load_chunks(name="chunks.jsonl"):
    path = OUT / name
    if not path.exists():
        run(verbose=False)
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


if __name__ == "__main__":
    run(verbose="-q" not in sys.argv)