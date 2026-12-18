# Commit ids before 2026-12-18

On 2026-12-18 the history was rewritten (`git filter-repo`) to remove a third-party PDF
that an early commit had added. Every commit got a new id; contents, messages, authors and
dates are unchanged. Run files and notes written before that day record the old ids
(`git_sha` in the JSON files, the `commit` column of the report, ids quoted in `notes.md`
and `docs/STATUS.md`). They are kept as recorded; this table maps each old id they cite to
the same commit in the current history.

| Date | Old id (as recorded) | Current id | Commit |
|---|---|---|---|
| 2026-12-03 | `027753f` | `3cb18f9` | data(eval): repeat the dev answer run at 89e640f |
| 2026-12-03 | `9c7a687` | `235ccf3` | docs: how-it-works diagrams and explorer screenshot |
| 2026-12-03 | `a3675d5` | `8c30686` | feat(answer): source check modes off, filter and partial |
| 2026-12-03 | `aeeaf45` | `c110185` | docs: note the thinking qwen3:30b judge was removed |
| 2026-12-03 | `c764f82` | `4d899a0` | docs: models, search explorer, contextual results and setup |
| 2026-12-03 | `e129779` | `89e640f` | docs: milestone 1b design, plan, status, setup and README |
| 2026-12-04 | `9778573` | `3ce7627` | feat(eval): resume an interrupted answer run |
| 2026-12-07 | `8595b1f` | `a3dfe72` | docs: answer review of the test run in notes and status |
| 2026-12-08 | `55f4bed` | `8ffec19` | data(eval): test retrieval run on golden set v2 |
| 2026-12-08 | `ae8e30b` | `07a432d` | data(eval): runs rescored on golden set v2 |
| 2026-12-09 | `fad4bf2` | `cae1841` | data(golden): golden set v3 with 54 English multi-hop items |
| 2026-12-10 | `6c61dfa` | `5a395e9` | data(eval): phase C grid on dev English and the rule for test |
| 2026-12-11 | `f06ee8a` | `a40318b` | data(eval): rerank benchmark on dev |
| 2026-12-11 | `f54d663` | `5971270` | data(eval): phase D adoption rule for the reranker, before the runs |
| 2026-12-17 | `720c13a` | `2957f1d` | data(eval): phase D dev retrieval and answers; bf16 passes dev |

The CI baseline (`eval/baselines/retrieval_fast.json`) records `97fc205`: the merge commit
GitHub builds to test a pull request, never part of `main` in either history.
