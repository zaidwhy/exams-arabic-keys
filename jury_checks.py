"""Jury-independence checks for the EXAMS recount: letter mapping against HELM's own exact_match, a second jury
that shares no model with the first, and a leave-one-out jury per reported model. Reads runs.json and instances.json."""
import collections
import json

LETTERS = {"أ": 0, "ب": 1, "ج": 2, "د": 3}
JURY_1 = ["anthropic_claude-opus-4-7", "anthropic_claude-sonnet-4-6", "openai_gpt-5.4-2026-03-05",
          "openai_gpt-5.1-2025-11-13", "google_gemini-2.5-flash-thinking-disabled",
          "qwen_qwen3.5-397b-a17b-thinking-disabled", "deepseek-ai_deepseek-v3.1",
          "google_gemma-4-31b-it-thinking-disabled", "mistralai_mistral-large-2512",
          "qwen_qwen3-235b-a22b-instruct-2507-fp8"]
JURY_2 = ["meta_llama-3.3-70b-instruct-turbo", "cohere_command-a-03-2025", "openai_gpt-4.1-2025-04-14",
          "anthropic_claude-haiku-4-5-20251001", "meta_llama-4-maverick-17b-128e-instruct-fp8",
          "qwen_qwen3-next-80b-a3b-instruct", "google_gemini-2.5-flash-lite-thinking-disabled",
          "openai_gpt-5.4-mini-2026-03-17"]
REPORT = ["arabicai_llm-x-2026-06-07", "arabicai_llm_x", "arabicai_llm_s", "local_incept-arabic-1",
          "anthropic_claude-opus-4-7", "openai_gpt-5.4-2026-03-05", "meta_llama-3.3-70b-instruct-turbo",
          "tiiuae_falcon3-7b-instruct", "inceptionai_jais-adapted-7b-chat"]

instances = json.load(open("instances.json", encoding="utf-8"))
runs = json.load(open("runs.json", encoding="utf-8"))
latest = {}
for key in runs:
    suite, subject, model = key.split("|")
    if (model, subject) not in latest or suite > latest[(model, subject)][0]:
        latest[(model, subject)] = (suite, key)
models = sorted({m for m, _ in latest})
item = {(s, i): x for s, d in instances.items() for i, x in d.items()}


def prediction(model, subject, iid):
    return runs[latest[(model, subject)][1]].get(iid)


def choice(model, subject, iid):
    text = ((prediction(model, subject, iid) or {}).get("pred") or "").strip()
    return LETTERS.get(text[:1]) if text else None


def rejected(jury, need):
    """Items where at least `need` jury members pick the same option and it is not the key."""
    out = {}
    for (s, i), x in item.items():
        votes = collections.Counter(choice(m, s, i) for m in jury)
        votes.pop(None, None)
        if votes:
            top, count = votes.most_common(1)[0]
            if count >= need and top not in x["gold"]:
                out[(s, i)] = top
    return out


def exact_match(model, keys):
    scores = [prediction(model, s, i)["em"] for s, i in keys if prediction(model, s, i)]
    return sum(scores) / len(scores)


mismatch = collections.Counter()
for m in models:
    for (s, i), x in item.items():
        p = prediction(m, s, i)
        if p and (choice(m, s, i) in x["gold"]) != (p["em"] == 1.0):
            mismatch[m] += 1
print("letter mapping vs HELM exact_match, disagreeing items per model:", dict(mismatch))

set_1 = rejected(JURY_1, len(JURY_1) - 1)
set_2 = rejected(JURY_2, len(JURY_2) - 1)
both = set(set_1) & set(set_2)
print(f"jury 1: {len(set_1)} items; jury 2 (no shared model): {len(set_2)} items; in both: {len(both)}; "
      f"same option chosen: {sum(set_1[k] == set_2[k] for k in both)}")
print(f"{'model':36s} {'EM jury-1 set':>14s} {'EM jury-2 set':>14s} {'leave-one-out n':>16s} {'EM':>6s}")
for m in REPORT:
    others = [x for x in models if "arabicai" not in x and x != m]
    own = rejected(others, int(0.75 * len(others)))
    print(f"{m:36s} {exact_match(m, set_1):14.3f} {exact_match(m, set_2):14.3f} {len(own):16d} {exact_match(m, own):6.3f}")
