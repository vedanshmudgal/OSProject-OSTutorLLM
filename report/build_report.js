const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType,
  ShadingType, AlignmentType, HeadingLevel, LevelFormat, BorderStyle,
} = require("docx");

const ROOT = path.join(__dirname, "..");
const stats = JSON.parse(fs.readFileSync(path.join(ROOT, "data/processed/stats.json")));
const m = JSON.parse(fs.readFileSync(path.join(ROOT, "results/metrics.json")));
const R = m.retrieval;
const W = 9602;
const FONT = "Calibri";

const p = (text, opts = {}) => new Paragraph({
  spacing: { after: 80, line: 264 }, ...opts,
  children: (Array.isArray(text) ? text : [text]).map(t => typeof t === "string" ? new TextRun({ text: t, font: FONT, size: 21 }) : t),
});
const b = t => new TextRun({ text: t, bold: true, font: FONT, size: 21 });
const h1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 160, after: 80 },
  children: [new TextRun({ text: t, bold: true, font: FONT, size: 26, color: "1F4E3D" })] });
const bullet = (parts) => new Paragraph({ numbering: { reference: "bul", level: 0 }, spacing: { after: 40, line: 252 },
  children: (Array.isArray(parts) ? parts : [parts]).map(t => typeof t === "string" ? new TextRun({ text: t, font: FONT, size: 21 }) : t) });
const img = (file, w, h) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 },
  children: [new ImageRun({ type: "png", data: fs.readFileSync(path.join(ROOT, file)), transformation: { width: w, height: h } })] });
const caption = t => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 },
  children: [new TextRun({ text: t, italics: true, font: FONT, size: 18, color: "555555" })] });

function table(header, rows, widths) {
  const border = { style: BorderStyle.SINGLE, size: 4, color: "BBBBBB" };
  const borders = { top: border, bottom: border, left: border, right: border };
  const cell = (t, i, head) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA }, borders,
    shading: head ? { type: ShadingType.CLEAR, fill: "DCEBE5", color: "auto" } : undefined,
    margins: { top: 40, bottom: 40, left: 90, right: 90 },
    children: [new Paragraph({ children: [new TextRun({ text: String(t), bold: head, font: FONT, size: 19 })] })],
  });
  return new Table({
    width: { size: widths.reduce((a, c) => a + c, 0), type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: header.map((t, i) => cell(t, i, true)) }),
      ...rows.map(r => new TableRow({ children: r.map((t, i) => cell(t, i, false)) }))],
  });
}
const gap = () => new Paragraph({ spacing: { after: 60 }, children: [] });
const f2 = x => Number(x).toFixed(2);
const pct = x => Math.round(x * 100) + "%";
const st = stats.by_source_type;

const children = [
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 },
    children: [new TextRun({ text: "OSTutorLLM: A RAG-based Operating Systems Tutor", bold: true, font: FONT, size: 32, color: "1F4E3D" })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 },
    children: [new TextRun({ text: "OS Lab Project Report  |  FastAPI + Groq (Qwen 3.6 27B) + Retrieval-Augmented Generation  |  Akshat Jain", font: FONT, size: 20, color: "555555" })] }),

  h1("1. Overview"),
  p("Our earlier prototype answered OS questions with FastAPI, the Groq API and Qwen 3.6 27B, with chat history for follow-ups. The case study listed dataset collection, preprocessing, embeddings and RAG retrieval as planned work. In this phase we built those parts. The tutor now searches an indexed OS knowledge base, sends the best matching notes to the LLM, and shows the sources with every answer. We also added an off-topic guard, a web chat interface, a viva practice mode, an offline fallback and an evaluation script."),

  h1("2. Dataset"),
  p(`We built a knowledge base of ${stats.documents} documents (${stats.raw_words} words) covering the seven source types proposed in the case study. Files are stored by type under data/raw/ so the source type is kept as metadata. The notes cover processes, threads, scheduling, synchronization, deadlocks, memory, virtual memory, file systems, disk scheduling, I/O and protection.`),
  table(["Source type", "Format", "Chunks", "Use in the tutor"], [
    ["Textbook notes (7 units)", "Markdown", st.textbook_notes, "Definitions, algorithms, formulas, worked examples"],
    ["Faculty notes", "PDF", st.faculty_notes, "I/O, DMA, buffering, protection (tests PDF extraction)"],
    ["Lecture transcript", "TXT", st.lecture_transcripts, "Teacher's emphasis on RR quantum and MLFQ (noisy speech text)"],
    ["Viva questions", "Markdown", st.viva_questions, "Short Q/A pairs, also used by the Viva mode"],
    ["Previous papers", "Markdown", st.previous_papers, "CAT/FAT style numericals with answer hints"],
    ["Lab solutions", "Markdown", st.lab_solutions, "fork, pipe, RR, pthreads, Banker's programs"],
    ["Linux manuals", "Markdown", st.linux_manuals, "ps, kill, chmod, /proc, shell scripting"],
  ], [2300, 1200, 900, 5202]),
  gap(),
  p([b("Evaluation set: "), `${m.n_questions} OS questions written in student style (different wording from the notes), each with a gold key phrase that must appear in the correct chunk and 3 answer keywords, plus ${m.n_ood} off-topic questions (cricket, recipes, maths and so on).`]),

  h1("3. Dataset Preprocessing"),
  p("preprocess.py turns the raw files into clean, searchable chunks in eight steps:"),
  bullet([b("Ingestion and extraction: "), "Markdown and text are read directly; PDFs are converted to text with pypdf."]),
  bullet([b("Cleaning: "), `regular expressions remove repeated page headers (${stats.headers_removed}), transcript timestamps (${stats.timestamps_removed}), filler words like "um", "uh", "so yeah" (${stats.fillers_removed}), [inaudible] tags, stuttered words ("with with") and extra spaces.`]),
  bullet([b("Section splitting: "), "documents are split on headings so each chunk belongs to one topic and section."]),
  bullet([b("Chunking: "), "sections longer than 120 words are cut at sentence boundaries with 30 words of overlap, so no sentence is broken."]),
  bullet([b("Metadata: "), "every chunk stores id, source file, source type, topic, section and word count."]),
  bullet([b("De-duplication: "), "exact duplicates (MD5 of normalised text) and near duplicates (Jaccard > 0.85 on 5-word shingles) are dropped. One repeated page in the memory notes was removed."]),
  bullet([b("Indexing: "), "chunks are indexed with TF-IDF (unigrams + bigrams, sublinear tf) and BM25. Topic and section titles are added to the indexed text, and common abbreviations (RR, TLB, PCB, MLFQ...) are expanded."]),
  table(["Raw words", "Clean words", "Noise items removed", "Sections", "Final chunks", "Avg words/chunk"],
    [[stats.raw_words, stats.clean_words, stats.headers_removed + stats.timestamps_removed + stats.fillers_removed, stats.sections, stats.final_chunks, stats.avg_chunk_words]],
    [1500, 1500, 1900, 1300, 1600, 1802]),

  h1("4. Code Implementation"),
  img("results/architecture.png", 600, 180),
  caption("Figure 1. Offline indexing pipeline and online question flow"),
  table(["File", "What it does"], [
    ["preprocess.py", "Extraction, cleaning, chunking, metadata, de-duplication, dataset statistics"],
    ["retriever.py", "TF-IDF, BM25 and Hybrid retrieval (reciprocal rank fusion of both rankings); optional BGE dense retriever"],
    ["tutor.py", "Core logic: off-topic guard, follow-up handling, prompt with numbered notes [S1..S4], Groq call, removes Qwen <think> text, history capped at 6 turns, offline fallback"],
    ["app.py", "FastAPI endpoints: /ask, /reset, /retrieve, /models, /stats, /viva, /health (+ Swagger at /docs)"],
    ["static/index.html", "Chat UI: RAG on/off, retriever choice, top-k, clickable citations, source panel with scores, viva card"],
    ["evaluate.py", "Retrieval metrics, ablation, off-topic threshold sweep, answer keyword coverage, charts"],
  ], [2100, 7502]),
  gap(),
  p([b("Off-topic guard. "), "A question is treated as OS only if its best TF-IDF similarity is at least 0.10 and at least 65% of its words exist in the course vocabulary. Short follow-ups such as \"give an example\" are joined with the last OS question before searching."]),
  p([b("Prompt. "), "The system prompt limits the model to OS topics and asks it to cite notes as [S1], [S2], to say when the notes do not cover a question, and to keep answers under 250 words."]),
  img("results/ui_screenshot.png", 560, 321),
  caption("Figure 2. Web interface: cited answer, follow-up, refused off-topic question and the retrieved-source panel"),

  h1("5. Metrics (Results)"),
  p([b("Retrieval. "), "For each question we check the rank of the first chunk containing the gold key phrase. Hit@k is the share of questions answered by a chunk in the top k; MRR is the mean of 1/rank."]),
  table(["Configuration", "Chunks", "Hit@1", "Hit@3", "MRR", "Latency (ms)"], [
    ["No preprocessing, fixed 120-word windows (TF-IDF)", R.naive_tfidf.chunks, f2(R.naive_tfidf["hit@1"]), f2(R.naive_tfidf["hit@3"]), f2(R.naive_tfidf.mrr), f2(R.naive_tfidf.avg_latency_ms)],
    ["Cleaned section chunks (TF-IDF)", R.tfidf_noheaders.chunks, f2(R.tfidf_noheaders["hit@1"]), f2(R.tfidf_noheaders["hit@3"]), f2(R.tfidf_noheaders.mrr), f2(R.tfidf_noheaders.avg_latency_ms)],
    ["+ section headers (TF-IDF)", R.tfidf_clean.chunks, f2(R.tfidf_clean["hit@1"]), f2(R.tfidf_clean["hit@3"]), f2(R.tfidf_clean.mrr), f2(R.tfidf_clean.avg_latency_ms)],
    ["+ section headers (BM25)", R.bm25_clean.chunks, f2(R.bm25_clean["hit@1"]), f2(R.bm25_clean["hit@3"]), f2(R.bm25_clean.mrr), f2(R.bm25_clean.avg_latency_ms)],
    ["+ section headers (Hybrid, used in app)", R.hybrid_clean.chunks, f2(R.hybrid_clean["hit@1"]), f2(R.hybrid_clean["hit@3"]), f2(R.hybrid_clean.mrr), f2(R.hybrid_clean.avg_latency_ms)],
  ], [4002, 900, 1000, 1000, 1000, 1700]),
  gap(),
  img("results/retrieval_metrics.png", 560, 254),
  caption("Figure 3. Retrieval quality across preprocessing and retriever choices"),
  p(`Cleaning alone made smaller, topic-pure chunks but did not raise Hit@1; adding the topic and section titles to each chunk did, from ${f2(R.tfidf_noheaders["hit@1"])} to ${f2(R.tfidf_clean["hit@1"])}. The hybrid retriever gave the best Hit@1 (${f2(R.hybrid_clean["hit@1"])}) and MRR (${f2(R.hybrid_clean.mrr)}) at about ${Math.round(R.hybrid_clean.avg_latency_ms)} ms per query.`),
  p([b("Off-topic guard. "), `With the similarity score alone (threshold 0.10), ${pct(m.ood["score_only_at_0.10"].in_domain_accepted)} of OS questions were accepted but only ${pct(m.ood["score_only_at_0.10"].ood_rejected)} of off-topic ones were rejected. Adding the vocabulary-coverage check raised rejection to ${pct(m.ood.score_plus_coverage.ood_rejected)} while still accepting ${pct(m.ood.score_plus_coverage.in_domain_accepted)} of OS questions.`]),
];

if (m.answers_llm) {
  const L = m.answers_llm;
  children.push(p([b("Answer quality (Groq, Qwen 3.6 27B). "), "Keyword coverage is the share of the 3 expected keywords present in the answer; citation rate is the share of answers citing a note."]));
  children.push(table(["Setup", "Keyword coverage", "Citation rate", "Off-topic refused", "Avg latency (ms)", "p95 latency (ms)"], [
    ["LLM only (old prototype)", pct(L.llm_only.keyword_coverage), pct(L.llm_only.citation_rate), pct(L.llm_only.ood_refusal_rate), L.llm_only.avg_latency_ms, L.llm_only.p95_latency_ms],
    ["LLM + RAG (this work)", pct(L.llm_rag.keyword_coverage), pct(L.llm_rag.citation_rate), pct(L.llm_rag.ood_refusal_rate), L.llm_rag.avg_latency_ms, L.llm_rag.p95_latency_ms],
  ], [2602, 1400, 1300, 1400, 1450, 1450]));
} else {
  children.push(p([b("Answer quality. "), `In offline mode (answer built from the top retrieved sentences) answers contained ${pct(m.answers_offline.keyword_coverage)} of the expected keywords and ${pct(m.answers_offline.citation_rate)} cited a source. The LLM comparison (RAG vs no RAG) is produced by running "python evaluate.py --llm" with a Groq key.`]));
}

children.push(
  h1("6. What Went Wrong"),
  bullet([b("A cleaning bug deleted whole sections. "), "The regex that removes stuttered words (\"with with\") also matched across line breaks, so a heading like \"Paging\" followed by a sentence starting with \"Paging\" was merged and the section body was lost. Four sections (Deadlock Prevention, Paging, Segmentation and Thrashing) disappeared. We found it only because the evaluation script checks that every gold phrase exists in the chunks. Fix: match spaces only, not newlines."]),
  bullet([b("Similarity score alone could not detect off-topic questions. "), "\"Write a poem about the monsoon\" matched the Copy-on-Write notes because of the word \"write\", and \"invest in mutual funds\" matched mutual exclusion. Half of the off-topic questions passed. We added the vocabulary-coverage check."]),
  bullet([b("Follow-up questions broke retrieval. "), "\"what is its time complexity\" has no OS words of its own. Our first fix joined every short question with the previous one, but then an off-topic question after an OS question was accepted, and the guard rejected \"Explain Banker's algorithm\" after a cricket question. We now join only very short or low-coverage questions, and only with the last accepted OS question."]),
  bullet([b("Metrics are optimistic. "), "Hit@3 is 1.00 for every setup because the corpus is small (85 chunks) and the questions were written by us; the thresholds were also tuned on the same questions. Hit@1 and MRR still separate the setups, but a larger held-out test set is needed."]),
  bullet([b("Model output and environment issues. "), "Qwen can return its reasoning inside <think> tags, which we strip. The prototype sent the full chat history every time, so token use grew with each turn; it is now capped at 6 turns. The BGE embedding model could not be downloaded in our test environment, so dense retrieval is coded but not evaluated, and an offline fallback answers from the notes when the API is unreachable."]),

  h1("7. Alternative Flow (Improvements)"),
  p([b("Proposed flow: "), "Question → LLM rewrites follow-ups into a standalone question → hybrid search (BM25 + BGE embeddings in FAISS/ChromaDB) returns top 20 → cross-encoder re-ranker keeps top 4 → LLM answers with citations → a second check verifies each sentence is supported by the notes → answer."]),
  bullet([b("Bigger, real dataset: "), "add the authorised textbook PDFs, faculty PPTs and past papers, and build a held-out test set of 200+ questions from previous papers."]),
  bullet([b("Dense + re-ranking retrieval: "), "BGE or E5 embeddings handle synonyms that TF-IDF misses (e.g. \"blocked\" vs \"waiting\"); a re-ranker improves Hit@1."]),
  bullet([b("Better evaluation: "), "measure faithfulness and answer relevance with an LLM judge (RAGAS style) and get ratings from classmates."]),
  bullet([b("Personalisation: "), "per-user login and history in SQLite, MCQ generation from chunks, and adaptive difficulty based on viva answers."]),
  bullet([b("Fine-tuning: "), "once enough Q/A pairs exist, a LoRA/QLoRA adapter on a smaller model could cut latency and API cost while RAG keeps answers grounded."]),
);

const doc = new Document({
  numbering: { config: [{ reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] }] },
  styles: { default: { document: { run: { font: FONT, size: 21 } } } },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1000, bottom: 1000, left: 1152, right: 1152 } } }, children }],
});
Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(path.join(__dirname, "OSTutorLLM_Report.docx"), buf);
  console.log("written");
});
