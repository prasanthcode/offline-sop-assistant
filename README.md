# Offline SOP Assistant (GxP-aware RAG)

## 1. Business problem
In pharma manufacturing, staff must follow the *current, approved* version of an SOP. Searching long controlled documents is slow, and using an outdated version or a guessed answer is a GMP/data-integrity risk. Many sites also cannot send documents to cloud AI services because of confidentiality and IP.

This tool answers SOP questions **fully offline**, only from **Effective** SOP versions, with **citations**, **refusal when unsure**, and a **tamper-evident audit trail**. It is an assistant for qualified staff, not a decision-maker.

## 2. Architecture
```
SOP files (.md) -> ingest.py: parse header + section chunks (doc ID, version, status, section)
                -> local embeddings (Ollama nomic-embed-text) -> numpy index (index/)
Question -> embed -> cosine search over Effective chunks only (top 4)
         -> similarity gate (refuse if too low)
         -> local LLM (Ollama qwen2.5) with strict prompt: answer only from context, cite [S#], else NOT_FOUND
         -> post-check: no citation => answer withheld
         -> answer + source sections shown; query logged to SQLite audit chain (SHA-256 linked)
```

## 3. Tech stack
| Part | Choice | Reason |
|---|---|---|
| LLM | Ollama + qwen2.5:3b (7b optional) | Local, CPU-friendly |
| Embeddings | nomic-embed-text via Ollama | One runtime, no PyTorch |
| Index | numpy cosine search over JSON chunks | Zero extra services; fine for thousands of chunks |
| UI | Streamlit | Fast to build |
| Audit | SQLite + hash chain | Tamper-evident, ALCOA+-aligned |

## 4. How to run (Windows, PowerShell)
Prerequisites (once, online): Python 3.10/3.11 and Ollama installed.
```
.\setup.ps1      # creates venv, installs packages, pulls models, builds index
# --- now you can disconnect from the internet ---
.\run.ps1        # opens the app at http://localhost:8501
python eval.py   # runs the 18-question evaluation (writes eval_results.md)
```
Hardware tested for: 16 GB RAM, CPU only (i7-13620H).

## 5. Compliance-oriented features
- **Version control:** superseded SOP v1.0 is indexed but never retrieved.
- **Grounding:** every statement cited; no citation or NOT_FOUND => refusal message.
- **Audit trail:** user, question, answer, sources, model, timestamp; hash-chained and verifiable in the UI.
- **Attributable:** User ID required before asking.
- **Human in the loop:** UI states output is a draft to verify against the controlled document.

## 6. Evaluation
Run `python eval.py`:
- Answer accuracy: 12/14
- Correct citation: 12/14
- Correct refusal (out-of-scope): 4/4

## 7. Limitations
- Small CPU model can misread complex or multi-section answers; 7b is better but slower.
- Embedding similarity threshold (`MIN_SIMILARITY`) is tuned on a small set.
- Markdown input only; scanned PDFs/tables/OCR are not handled.
- Synthetic SOPs; no real validation (CSV/CSA) performed. Evaluation is a mini-verification only.
- Audit chain detects edits to the log but is not a substitute for a Part 11-compliant system (no e-signatures, no role-based access).
- Single-user, no authentication.

## 8. Potential improvements
- Hybrid retrieval (BM25 + vectors) and a reranker.
- PDF/DOCX ingestion with layout-aware table handling and OCR.
- Role-based access and real authentication with e-signatures.
- Integration with a DMS/eQMS via API so "Effective" status is read live.
- Larger evaluation set, with unit tests and formal validation documentation (IQ/OQ/PQ-style).
- Extend to deviation-to-CAPA drafting and change-control impact analysis.

## 9. Note on research
amplelogic.com was used for business context. The gxmind.com URL in the brief resolved to a web design agency; clarification was requested from the recruiter.

## 10. Previous work and one improvement
(Fill in: project, stack, link/screenshots, and one specific, evidence-based improvement.)
