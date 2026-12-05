"""Retrieval + strict-citation generation. Only 'Effective' SOP versions are ever retrieved."""
import json
import re

import numpy as np
import ollama

from config import CHAT_MODEL, EMBED_MODEL, INDEX_DIR, MIN_SIMILARITY, OLLAMA_HOST, TOP_K

REFUSAL = "I could not find this in the approved, effective SOPs. Please consult QA or the controlled document."

SYSTEM_PROMPT = """You are a documentation assistant for a regulated pharmaceutical company.
Answer ONLY using the numbered context excerpts provided.
Rules:
1. Never use outside knowledge or guess.
2. Cite every statement with its source tag, e.g. [S1] or [S2].
3. If the excerpts do not contain the answer, reply with exactly: NOT_FOUND
4. Be concise (1-4 sentences). Quote numbers, timelines and roles exactly as written.
5. You assist qualified staff; you do not make compliance decisions."""

_client = ollama.Client(host=OLLAMA_HOST)
_cache = {}


def _load():
    if not _cache:
        _cache["emb"] = np.load(INDEX_DIR / "emb.npy")
        _cache["chunks"] = json.loads((INDEX_DIR / "chunks.json").read_text(encoding="utf-8"))
    return _cache["emb"], _cache["chunks"]


def reload_index():
    _cache.clear()


def list_documents():
    _, chunks = _load()
    docs = {(c["doc_id"], c["version"], c["status"], c["doc_title"]) for c in chunks}
    return sorted(docs)


def retrieve(question, k=TOP_K):
    emb, chunks = _load()
    qv = np.array(_client.embed(model=EMBED_MODEL, input=["search_query: " + question])["embeddings"][0], dtype="float32")
    qv /= np.linalg.norm(qv)
    sims = emb @ qv
    for i, c in enumerate(chunks):           # version control: never retrieve superseded/draft content
        if c["status"] != "Effective":
            sims[i] = -1
    top = np.argsort(-sims)[:k]
    return [(chunks[i], float(sims[i])) for i in top if sims[i] > -1]


def answer(question, model=CHAT_MODEL):
    hits = retrieve(question)
    top_score = hits[0][1] if hits else 0.0
    base = {"question": question, "model": model, "top_score": top_score, "sources": [], "refused": True}
    if not hits or top_score < MIN_SIMILARITY:
        return {**base, "answer": REFUSAL, "reason": "low_similarity"}

    context = "\n\n".join(
        f"[S{n}] {c['doc_id']} v{c['version']} | Section {c['section']}\n{c['text']}"
        for n, (c, _) in enumerate(hits, 1))
    resp = _client.chat(model=model, options={"temperature": 0}, messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}])
    text = resp["message"]["content"].strip()

    cited = sorted({int(n) for n in re.findall(r"\[S(\d+)\]", text) if 1 <= int(n) <= len(hits)})
    if "NOT_FOUND" in text or not cited:      # refuse if model says so, or answer has no citation
        return {**base, "answer": REFUSAL, "reason": "not_found" if "NOT_FOUND" in text else "no_citation"}

    sources = [{"tag": f"S{n}", "doc_id": hits[n-1][0]["doc_id"], "version": hits[n-1][0]["version"],
                "section": hits[n-1][0]["section"], "text": hits[n-1][0]["text"],
                "score": round(hits[n-1][1], 3)} for n in cited]
    return {**base, "answer": text, "refused": False, "reason": "ok", "sources": sources}
