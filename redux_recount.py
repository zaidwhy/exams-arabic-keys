"""Re-score the HELM Arabic EXAMS predictions against the Redux corrected keys (inceptlabs/Arabic_EXAMS-Redux,
audit/test.jsonl), and compare Redux's changed items with the 148 consensus-reject items."""
import collections
import json

LETTERS = {"أ": 0, "ب": 1, "ج": 2, "د": 3}
instances = json.load(open("instances.json", encoding="utf-8"))
runs = json.load(open("runs.json", encoding="utf-8"))
consensus = {(s, i) for s, i, _ in json.load(open("cons_session.json", encoding="utf-8"))}
audit = {a["id"]: a for a in map(json.loads, open("redux/audit_test.jsonl", encoding="utf-8"))}

latest = {}
for key in runs:
    suite, subject, model = key.split("|")
    if (model, subject) not in latest or suite > latest[(model, subject)][0]:
        latest[(model, subject)] = (suite, key)
models = sorted({m for m, _ in latest})
item = {(s, i): x for s, d in instances.items() for i, x in d.items()}

order_kept = sum(1 for (s, i), x in item.items()
                 if i in audit and list(audit[i]["original_choices"].values()) == x["refs"]
                 and "ABCD".index(audit[i]["original_answer"]) == x["gold"][0])
print(f"HELM items {len(item)}; found in Redux audit {sum(i in audit for _, i in item)}; "
      f"same original options and key {order_kept}")
changed = {(s, i) for (s, i) in item if audit.get(i, {}).get("answer_changed")}
print("Redux changed keys:", len(changed), "| change sources:",
      dict(collections.Counter(audit[i]["answer_change_source"] for _, i in changed)))
print(f"overlap with 148: {len(changed & consensus)}; 148 not changed by Redux: {len(consensus - changed)}; "
      f"Redux changes outside 148: {len(changed - consensus)}")
fixed = {(s, i): "ABCD".index(audit[i]["final_answer"]) for (s, i) in item}


def picked(m, s, i):
    p = runs[latest[(m, s)][1]].get(i)
    text = ((p or {}).get("pred") or "").strip()
    return LETTERS.get(text[:1]) if text else None


def column(m, key_of):
    per = []
    for s in instances:
        hits = [picked(m, s, i) == key_of(s, i) for i in instances[s]]
        per.append(sum(hits) / len(hits))
    return sum(per) / len(per)


rows = []
for m in models:
    on_changed_old = sum(picked(m, s, i) == item[(s, i)]["gold"][0] for s, i in changed) / len(changed)
    on_changed_new = sum(picked(m, s, i) == fixed[(s, i)] for s, i in changed) / len(changed)
    rows.append((m, column(m, lambda s, i: item[(s, i)]["gold"][0]), column(m, lambda s, i: fixed[(s, i)]),
                 on_changed_old, on_changed_new))
rows.sort(key=lambda r: -r[1])
print(f"\n{'model':46s} {'EXAMS old':>9s} {'Redux':>6s} {'old key on changed':>18s} {'Redux key on changed':>20s}")
for r in rows:
    print(f"{r[0]:46s} {r[1]:9.3f} {r[2]:6.3f} {r[3]:18.3f} {r[4]:20.3f}")
