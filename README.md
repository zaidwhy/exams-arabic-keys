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
| `redux_recount.txt` | Output of `redux_recount.py`: every model re-scored against the corrected keys of `inceptlabs/Arabic_EXAMS-Redux` (audit/test.jsonl, downloaded 2026-11-27 into `redux/`) |
| `rejected_items.csv` | The 148 items where at least 9 of 10 jury models pick the same option and it is not the key (HELM instance id, key, jury choice) |

Question text is not redistributed here; `fetch_helm.py` downloads it. Source dataset: `mhardalov/exams` (EXAMS, Hardalov et al., EMNLP 2020), config `multilingual`, Arabic rows.

## Prior work

The wrong keys themselves are already documented: `inceptlabs/Arabic_EXAMS-Redux` (Hugging Face, created 2026-04-30) re-checked the Arabic split and changed 190 of 562 keys (180 of the 537 test items HELM uses), 178 of them by a cross-model judge with cited reasons. 143 of the 148 consensus-reject items here are among its changes. The text corruption is reported in mhardalov/exams-qa issue #3. This repo measures how the HELM Arabic leaderboard, which still scores with the original keys, changes under corrected keys and how each model agrees with the original wrong keys.

## Limits

The item list is defined by model votes, not by a human reader. A reader fluent in Arabic has not yet confirmed each key. The scripts measure agreement with the key; they say nothing about why a model agrees with it.
