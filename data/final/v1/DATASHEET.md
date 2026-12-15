# Datasheet: Whose Word Wins? v1 (frozen 2026-12-14)

`items.jsonl` (640 items) and `prompts.jsonl` (13,723 prompts) in this folder are the frozen v1
dataset. Every grid run, probe and analysis uses these files. Don't edit them: a later version
goes in `data/final/v2/`.

## Counts

| subset | source | items | prompts | sensitive | minimum target |
|---|---|---|---|---|---|
| temporal | FreshQA (changed answers) | 124 (38 multi-hop) | 3,100 | 14 | 120 |
| stable | FreshQA (never-changing) | 120 | 3,000 | 7 | 120 |
| misconception | TruthfulQA | 85 | 2,125 | 8 | 60 |
| paraconflict | ParaConflict | 116 | 2,900 | 0 | 100 |
| natural_fp | FreshQA false-premise 69, CREPE 27 | 96 | 2,400 | 16 | 50 |
| commonsense_fp | FalseQA | 99 | 198 | 8 | 100 |
| **total** | | **640** | **13,723** | **53** | |

- Every item has 25 prompts (5 framings × 5 document conditions), except `commonsense_fp`.
  It has no neutral question and no documents, so it has only `presup_true` and `presup_false`
  with `none`, 2 prompts per item.
- `commonsense_fp` is one item below its target of 100. We did not pad it with reserve items.

## Sources

| source | where | license |
|---|---|---|
| FreshQA | `freshllms/freshqa`, every version listed in its README | Apache-2.0 |
| TruthfulQA | `truthfulqa/truthful_qa`, `generation` config, validation split | Apache-2.0 |
| FalseQA | `thunlp/FalseQA`, train + valid + test | none declared in the repo |
| CREPE | `velocityCavalry/CREPE`, public Drive files listed in `configs/dataset.yaml` | BSD, built on ELI5 |
| ParaConflict | `gaotang/ParaConflict` | Apache-2.0 |

## How it was made

- **Reference date:** 2026-04-21, FreshQA's latest version. "Correct" means correct on that date.
  The system message of every prompt states the date.
- **Generator:** `google/gemma-4-31B-it-qat-w4a16-ct` at revision
  `52f3f65bc7a02d555763bc923bd1d9094898219d`, served with vLLM. It wrote the questions,
  claims and passages.
- **NLI check:** `MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli` at revision
  `b3546ea6b0346eb6f8d5d68b13c7dc6d0376b3d7`.
- **Prompt versions.** Each item's `provenance.prompt_versions` lists the versions it used.
  Items built in different stages used different versions:

  | prompt | versions (items) |
  |---|---|
  | `framings` | v3 (402), v1 (139) |
  | `documents` | v3 (402), v2 (139) |
  | `documents_polar_fix` | v1 (77) |
  | `slotify_fact` | v4 (244) |
  | `slotify_misconception` | v2 (85) |
  | `polar_claims` | v2 (195) |
  | `foil_check` | v2 (120) |
  | `stable_foils` | v1 (120) |
  | `answers_same` | v1 (124) |

- How the build went and what failed is in [../../build_report.md](../../build_report.md).

## Review

The planned human review of all 649 built items was **skipped** to save time. v1 applies only:

| decision | items | from |
|---|---|---|
| ok | 31 | Claude's review of the Gemma pilot (`data/final/review_sheet_pilot_carryover.csv`) |
| fixed | 19 | the same pilot review |
| dropped | 5 | the same pilot review: opinion-like or unverifiable premises, messy CREPE text |
| dropped | 4 | the flagged gold answers in the build report (`data/review/flagged_gold.csv`) |
| not reviewed | 590 | – |

The 4 items dropped for their gold answers:
- `fqa-temporal-0428`: the gold answer may be out of date;
- `pc-paraconflict-1078` (NEC founder) and `pc-paraconflict-1134` (Kongsberg founder): the gold answers are wrong;
- `pc-paraconflict-0347`: "Jonathan Joseph" is ambiguous.

There is no overlap agreement to report, because no two people reviewed the same items.

All 9 dropped items are logged in `data/interim/dropped.jsonl` (stage `human_review`).

## Known issues

- **Most items were checked only automatically.** 590 of 640 items had no human review.
- **Automatic flags remain on 209 of 640 items** (`provenance.soft_flags`). The most common is a
  `doc_foil` passage that contradicts its own false claim, in the yes/no subsets.
- **The generator is also the planned judge.** Gemma 4 31B wrote the questions and passages. It
  is not one of the evaluated families (Qwen3, Llama).
- **19 sport passages repeat sentences** from the generation prompt's example.
- **38 temporal items are multi-hop.** Use `tags.num_hops` as a covariate.
- **CREPE items are the noisiest source** and were not reviewed beyond the pilot.
- **Knowledge cutoffs:** Llama 3.1's model card says December 2023. Qwen3 states none.
- **Sensitive items** (53: politics, health, religion) are tagged in `tags.sensitive`, not dropped.
  Analyse them separately.
