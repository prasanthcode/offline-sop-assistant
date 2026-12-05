"""Mini validation run: accuracy, citation correctness, and refusal on out-of-scope questions."""
import json
import sys

import rag
from config import BASE, CHAT_MODEL

model = sys.argv[1] if len(sys.argv) > 1 else CHAT_MODEL
tests = json.loads((BASE / "eval_questions.json").read_text(encoding="utf-8"))
rows, ans_ok, cite_ok, ref_ok, n_in, n_out = [], 0, 0, 0, 0, 0

for t in tests:
    r = rag.answer(t["q"], model)
    if t["doc"] is None:
        n_out += 1
        ok = r["refused"]
        ref_ok += ok
        rows.append((t["q"], "OUT-OF-SCOPE", "PASS" if ok else "FAIL", "-", r["top_score"], r["answer"][:70]))
    else:
        n_in += 1
        a = r["answer"].lower()
        a_ok = (not r["refused"]) and any(k in a for k in t["any"]) and not any(f in a for f in t.get("forbid", []))
        c_ok = t["doc"] in [s["doc_id"] for s in r["sources"]]
        ans_ok += a_ok
        cite_ok += c_ok
        rows.append((t["q"], "IN-SCOPE", "PASS" if a_ok else "FAIL", "PASS" if c_ok else "FAIL", r["top_score"], r["answer"][:70]))
    print(rows[-1][:5])

summary = (f"Model: {model}\nAnswer accuracy: {ans_ok}/{n_in}\nCorrect citation: {cite_ok}/{n_in}\n"
           f"Correct refusal (out-of-scope): {ref_ok}/{n_out}")
print("\n" + summary)
with open(BASE / "eval_results.md", "w", encoding="utf-8") as f:
    f.write("# Evaluation results\n\n" + summary + "\n\n| Question | Type | Answer | Citation | Top sim | Output |\n|---|---|---|---|---|---|\n")
    for r in rows:
        f.write("| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in r) + " |\n")
