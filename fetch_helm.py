"""Fetch every arabic_exams run of the HELM Arabic v2.2.0 release (suites v2.0.0, v2.1.0, v2.2.0) from the public bucket.

Writes runs.json: {suite|subject|model: {instance_id: {"pred": text, "em": float}}} and instances.json: {subject: {id: {...}}}.
"""
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

BUCKET = "https://storage.googleapis.com/crfm-helm-public/"
LIST = "https://storage.googleapis.com/storage/v1/b/crfm-helm-public/o?"
SUITES = ["v2.0.0", "v2.1.0", "v2.2.0"]
HERE = Path(__file__).parent


def get(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except OSError:
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(url)


def run_dirs(suite):
    q = urllib.parse.urlencode({"prefix": f"arabic/benchmark_output/runs/{suite}/arabic_exams", "delimiter": "/",
                                "maxResults": 1000})
    return get(LIST + q).get("prefixes", [])


runs, instances = {}, {}
for suite in SUITES:
    for d in run_dirs(suite):
        m = re.search(r"subject=([^,]+),.*model=([^,/]+)", d)
        subject, model = m.group(1), m.group(2)
        preds = get(BUCKET + urllib.parse.quote(d) + "display_predictions.json")
        runs[f"{suite}|{subject}|{model}"] = {p["instance_id"]: {"pred": p.get("predicted_text"),
                                                                 "em": p["stats"].get("exact_match")} for p in preds}
        if subject not in instances:
            inst = get(BUCKET + urllib.parse.quote(d) + "instances.json")
            instances[subject] = {i["id"]: {"q": i["input"]["text"],
                                            "refs": [r["output"]["text"] for r in i["references"]],
                                            "gold": [k for k, r in enumerate(i["references"]) if "correct" in r["tags"]]}
                                  for i in inst}
        print(suite, subject, model, len(preds), flush=True)
json.dump(runs, open(HERE / "runs.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump(instances, open(HERE / "instances.json", "w", encoding="utf-8"), ensure_ascii=False)
