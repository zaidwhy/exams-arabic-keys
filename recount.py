"""Recount HELM Arabic EXAMS from per-item predictions: consensus-reject items, per-model accuracy inside and
outside them, and the EXAMS column with them removed. Latest suite per model wins (v2.2.0 > v2.1.0 > v2.0.0)."""
import collections
import json
import sys

LETTERS = {"أ": 0, "ب": 1, "ج": 2, "د": 3}
I = json.load(open("instances.json", encoding="utf-8"))
R = json.load(open("runs.json", encoding="utf-8"))
JURY = sys.argv[1].split(",") if len(sys.argv) > 1 else [
    "anthropic_claude-opus-4-7", "anthropic_claude-sonnet-4-6", "openai_gpt-5.4-2026-03-05", "openai_gpt-5.1-2025-11-13",
    "google_gemini-2.5-flash-thinking-disabled", "qwen_qwen3.5-397b-a17b-thinking-disabled", "deepseek-ai_deepseek-v3.1",
    "google_gemma-4-31b-it-thinking-disabled", "mistralai_mistral-large-2512", "qwen_qwen3-235b-a22b-instruct-2507-fp8"]

latest = {}
for key in R:
    suite, subject, model = key.split("|")
    if (model, subject) not in latest or suite > latest[(model, subject)][0]:
        latest[(model, subject)] = (suite, key)
models = sorted({m for m, _ in latest})
item = {(s, i): x for s, d in I.items() for i, x in d.items()}


def pred(model, s, i):
    p = R[latest[(model, s)][1]].get(i)
    return p if p else None


unparsed = collections.Counter()
choice = {}
for m in models:
    for (s, i) in item:
        p = pred(m, s, i)
        if p is None:
            continue
        txt = (p["pred"] or "").strip()
        choice[(m, s, i)] = LETTERS.get(txt[:1]) if txt else None
        if choice[(m, s, i)] is None:
            unparsed[m] += 1

cons = []
for (s, i), x in item.items():
    votes = collections.Counter(choice.get((m, s, i)) for m in JURY)
    votes.pop(None, None)
    if not votes:
        continue
    top, n = votes.most_common(1)[0]
    if n >= len(JURY) - 1 and top not in x["gold"]:
        cons.append((s, i, top))
cons_set = {(s, i) for s, i, _ in cons}
print("jury", len(JURY), "items", len(item), "consensus-reject", len(cons), collections.Counter(s for s, _, _ in cons))


def exams_score(m, drop):
    # HELM's EXAMS column is the mean over subject runs of mean exact match
    per = []
    for s in I:
        ems = [pred(m, s, i)["em"] for i in I[s] if (s, i) not in drop and pred(m, s, i)]
        if ems:
            per.append(sum(ems) / len(ems))
    return sum(per) / len(per)


rows = []
for m in models:
    inside = [pred(m, s, i)["em"] for s, i in cons_set if pred(m, s, i)]
    outside = [pred(m, s, i)["em"] for (s, i) in item if (s, i) not in cons_set and pred(m, s, i)]
    agree_cons = sum(choice.get((m, s, i)) == top for s, i, top in cons) / len(cons)
    rows.append((m, exams_score(m, set()), exams_score(m, cons_set), sum(inside) / len(inside),
                 sum(outside) / len(outside), agree_cons, unparsed[m]))
rows.sort(key=lambda r: -r[1])
print(f"{'model':48s} {'EXAMS':>6s} {'drop':>6s} {'on148':>6s} {'rest':>6s} {'=jury':>6s} unparsed")
for r in rows:
    print(f"{r[0]:48s} {r[1]:6.3f} {r[2]:6.3f} {r[3]:6.3f} {r[4]:6.3f} {r[5]:6.3f} {r[6]}")
json.dump([[s, i, t] for s, i, t in cons], open("cons_session.json", "w", encoding="utf-8"))
