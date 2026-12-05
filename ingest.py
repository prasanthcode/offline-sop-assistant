"""Parse SOP markdown files -> section-level chunks with metadata -> embeddings (all local)."""
import json
import re

import numpy as np
import ollama

from config import EMBED_MODEL, INDEX_DIR, OLLAMA_HOST, SOP_DIR


def parse_sop(path):
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"\n(?=## )", text)
    meta = {}
    for line in parts[0].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip().lower().replace(" ", "_")] = v.strip()
    chunks = []
    for sec in parts[1:]:
        lines = sec.strip().splitlines()
        title = lines[0].lstrip("# ").strip()
        body = "\n".join(lines[1:]).strip()
        for piece in split_long(body):
            chunks.append({
                "doc_id": meta["doc_id"],
                "doc_title": meta["title"],
                "version": meta["version"],
                "status": meta["status"],
                "effective_date": meta.get("effective_date", ""),
                "section": title,
                "text": piece,
                "file": path.name,
            })
    return chunks


def split_long(body, limit=1000):
    if len(body) <= limit:
        return [body]
    out, cur = [], ""
    for para in body.split("\n\n"):
        if len(cur) + len(para) > limit and cur:
            out.append(cur.strip())
            cur = ""
        cur += para + "\n\n"
    if cur.strip():
        out.append(cur.strip())
    return out


def build():
    client = ollama.Client(host=OLLAMA_HOST)
    chunks = []
    for p in sorted(SOP_DIR.glob("*.md")):
        chunks.extend(parse_sop(p))
    texts = [f"search_document: {c['doc_id']} {c['doc_title']} - {c['section']}\n{c['text']}" for c in chunks]
    vecs = []
    for i in range(0, len(texts), 16):
        vecs.extend(client.embed(model=EMBED_MODEL, input=texts[i:i + 16])["embeddings"])
    emb = np.array(vecs, dtype="float32")
    emb /= np.linalg.norm(emb, axis=1, keepdims=True)
    INDEX_DIR.mkdir(exist_ok=True)
    np.save(INDEX_DIR / "emb.npy", emb)
    (INDEX_DIR / "chunks.json").write_text(json.dumps(chunks, indent=1), encoding="utf-8")
    return len(chunks)


if __name__ == "__main__":
    print(f"Indexed {build()} chunks.")
