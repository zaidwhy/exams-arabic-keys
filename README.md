# exams-arabic-keys

Recount of the Arabic EXAMS column of the HELM Arabic leaderboard (release v2.2.0) from the per-item predictions Stanford CRFM publishes, to measure how often models reject the dataset's answer key and how each model scores on those items.

## What I found

The HELM Arabic leaderboard (v2.2.0) scores 41 models on 537 questions from the Arabic part of EXAMS, using the answer keys that ship with the dataset. Quite a few of those keys look wrong, and once you account for that, the leaderboard reads very differently.

**About a quarter of the keys don't hold up.** I took ten strong models from six labs as a jury. On 148 of the 537 questions (28%), at least 9 of the 10 chose the same answer, and it wasn't the key. Most of these are Social (96), then Islamic Studies (21), Biology (19), Physics (9) and Science (3). To check the jury wasn't the problem, I built a second one with no model in common with the first. It flags 144 questions; 133 are on both lists, and on every one of those 133 both juries pick the same answer.

**Models that weren't on the jury see it too.** On those 148 questions, Claude Haiku 4.5 and GPT-4.1 agree with the key only 0.7% of the time, and Gemini 2.5 Flash Lite 2.0%. On the remaining 389 questions the same models score between 83% and 85%.

**Someone else found the same questions independently.** `inceptlabs/Arabic_EXAMS-Redux` re-audited the Arabic split and changed 180 of these 537 keys. 143 of my 148 are among their changes.

**Three models stand out.** Almost every model scores 20.3% or less on the 148 questions. The exceptions are three models from one provider: `arabicai_llm-x-2026-06-07` (81.8%), `arabicai_llm_x` (73.6%) and `arabicai_llm_s` (63.5%), which mostly agree with the original keys. The pattern holds on the second jury's list and in a leave-one-out check. I don't know why this happens, and I'm not suggesting a cause.

**The ranking changes a lot.** Scored against the Redux keys:

| Model | Rank on HELM keys | Rank on Redux keys | Redux score |
|---|---|---|---|
| arabicai_llm-x-2026-06-07 | 1 | 35 | 57.7% |
| local_incept-arabic-1 | 2 | 5 | 91.7% |
| arabicai_llm_x | 3 | 37 | 52.9% |
| claude-opus-4-7 | 5 | 1 | 95.7% |
| claude-sonnet-4-6 | 6 | 2 | 93.8% |

Every model's numbers are in `recount.txt`, `jury_checks.txt` and `redux_recount.txt`.

I wrote to the EXAMS authors and to Stanford CRFM about this on 25 November 2026, before making the repo public.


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

The item list is defined by model votes, not by a human reader. A reader fluent in Arabic has not yet confirmed each key. The scripts measure agreement with the key; they say nothing about why a model agrees with it. The Redux keys come from a cross-model judge plus a small manual review, and Redux was published by Incept, whose own model is on this leaderboard. My recount matches HELM's exact-match scores except on 11 item-model pairs across 4 models.
