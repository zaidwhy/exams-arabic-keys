# exams-arabic-keys

Recount of the Arabic EXAMS column of the HELM Arabic leaderboard (release v2.2.0) from the per-item predictions Stanford CRFM publishes, to measure how often models reject the dataset's answer key and how each model scores on those items.

Status: private working copy. Findings text to be written by the author.

## Run

Python 3.10+, standard library only.

```
python -X utf8 fetch_helm.py     # 205 run folders from the public bucket crfm-helm-public/arabic -> runs.json, instances.json
python -X utf8 recount.py        # consensus-reject items, per-model exact match inside and outside them
python -X utf8 jury_checks.py    # second jury with no shared model, leave-one-out jury
```

## Files

| File | Content |
|---|---|
| `recount.txt` | Output of `recount.py` on 2026-11-24: 41 models, 537 items |
| `jury_checks.txt` | Output of `jury_checks.py` on 2026-11-24 |
| `rejected_items.csv` | The 148 items where at least 9 of 10 jury models pick the same option and it is not the key (HELM instance id, key, jury choice) |

Question text is not redistributed here; `fetch_helm.py` downloads it. Source dataset: `mhardalov/exams` (EXAMS, Hardalov et al., EMNLP 2020), config `multilingual`, Arabic rows.

## Limits

The item list is defined by model votes, not by a human reader. A reader fluent in Arabic has not yet confirmed each key. The scripts measure agreement with the key; they say nothing about why a model agrees with it.
