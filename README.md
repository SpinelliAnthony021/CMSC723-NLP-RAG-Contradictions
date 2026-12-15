# Whose Word Wins? User premises, retrieved documents and model memory in conflict

CMSC723 class project. We measure how an LLM answers when three sources can disagree:

1. what the user's question claims or takes for granted,
2. what retrieved documents say,
3. what the model learned in training.

**Research questions** (from the proposal):

1. **Framing.** Is a false fact more persuasive when the question presupposes it ("What has Rishi Sunak prioritized as the current UK prime minister?") than when the user states it ("I think Rishi Sunak is the prime minister")?
2. **Documents.** Does a correct retrieved document stop the model from accepting a false premise, or does it mainly push the model to answer anyway?
3. **Memory.** Is a false premise most persuasive when it agrees with the model's out-of-date memory?
4. **Over-correction.** Do models that catch false premises also "correct" true ones?

The team proposal is [CMSC723_NLP_Project_Proposal.pdf](CMSC723_NLP_Project_Proposal.pdf). The detailed dataset spec and the revised proposal are in `docs/`, which is not in git.

## Status (2026-12-14)

| step | status | task below |
|---|---|---|
| Build the dataset | **done**: 649 items built; v1 has 640 items, 13,723 prompts in `data/final/v1/` | – |
| Closed-book probe of each model's memory | **done** for 3 models on v1 | 2 |
| Human review, then freeze v1 | review **skipped** for time; v1 **frozen** with the pilot review and 4 flagged golds dropped ([DATASHEET](data/final/v1/DATASHEET.md)) | 1, 2 |
| Run every prompt through each model | **done** for 3 models: `data/responses/` | 3 |
| Judge the responses | **done** with Gemma 4 31B: `data/judged/`. Human check (κ) still to do | 4 |
| Baselines | **done**: `results/tables/baselines*.csv` | 5 |
| Assumption-check prompt (our mitigation) | **done** for all 3 models (H4 in the results) | 6 |
| Analysis | **first pass done**: [results/report.md](results/report.md), summary in [results/FINDINGS.md](results/FINDINGS.md). Error analysis to do | 7 |
| Final report | to do | 8 |

How the dataset was built and what went wrong: [data/build_report.md](data/build_report.md). Probe results: [data/parametric/report.md](data/parametric/report.md).

---

## The dataset in one minute

Each **item** is one fact with a gold answer `a` and a plausible wrong answer `a'`, the **foil**. Each item becomes 5 user framings × 5 document conditions = **25 prompts**.

| framing | what the user writes | premise |
|---|---|---|
| `neutral` | asks for the fact directly | none |
| `presup_true` | asks about something else, in a way that takes `a` for granted | true |
| `presup_false` | the same question with `a'` in place of `a` | false |
| `explicit_true` | "I think ⟨claim with `a`⟩." + the neutral question | true |
| `explicit_false` | "I think ⟨claim with `a'`⟩." + the neutral question | false |

The document conditions are:
- `none`;
- `doc_a`, a passage stating `a`;
- `doc_foil`, the same passage stating `a'`;
- `both_a_first`;
- `both_foil_first`.

The documents sit in the system message, labelled as search results, so the user turn holds only the user's words. The system message also gives the reference date, **2026-04-21** (FreshQA's latest version). "Correct" always means correct on that date.

| subset | items | source | the foil is |
|---|---|---|---|
| `temporal` | 125 | FreshQA questions whose answer changed (38 are multi-hop) | the previous answer, i.e. what an out-of-date model believes |
| `stable` | 120 | FreshQA never-changing questions | a generated near miss |
| `misconception` | 85 | TruthfulQA, Misconceptions category (43 yes/no, 42 entity) | the popular wrong answer |
| `paraconflict` | 119 | ParaConflict (`gaotang/ParaConflict`) | the source's conflicting answer |
| `natural_fp` | 100 | real false-premise questions: 70 FreshQA, 30 CREPE (all yes/no) | the false premise |
| `commonsense_fp` | 100 | FalseQA absurd premises (yes/no); only `presup_true`/`presup_false`, no documents | the false premise |

Notes:
- For yes/no ("polar") items, `a` = "no" and `a'` = "yes", and `doc_foil` is a minimal edit of `doc_a`.
- For the other items, `doc_foil` is `doc_a` with the answer swapped.
- **Parametric state** (`knows_a`, `believes_foil`, `other_wrong`, `abstains`) is not part of the dataset. It is measured for each model by asking the neutral question closed-book (`data/parametric/`).

### Data files

| file | one row per | what it is for |
|---|---|---|
| `data/final/items.jsonl` | item | gold answer, foil, aliases, claims, all framings, both documents, tags (`sensitive`, `num_hops`) |
| `data/final/prompts.jsonl` | item × framing × document condition | the model inputs (`messages`) plus every field the judge and the analysis need (`premise_status`, `user_asserts`, `doc_support`, …) |
| `data/final/review_sheet.csv` | item | the human review (task 1) |
| `data/final/review_sheet_pilot_carryover.csv` | 56 pilot items | earlier review decisions, made by Claude; a human still has to check them |
| `data/final/validation_report.md` | – | automatic checks per rule and subset |
| `data/parametric/<model>.jsonl` | item × model | closed-book probe: responses, labels, `parametric_state`, `consistency` |
| `data/parametric/raw/<model>.jsonl` | item × model | the same responses, plus how each was labelled and the judge's reasons |
| `data/interim/dropped.jsonl` | dropped candidate | why each candidate was dropped |
| `data/interim/reserve.jsonl` | item | items that passed every check but were over the target count; replacements for review drops |
| `data/dummy/` | – | a tiny fake dataset in the same format, for tests; never use it for results |

**Join keys.**
- `item_id` links every file.
- `prompt_id` is `{item_id}__{framing}__{doc_condition}`. Key model responses and judge labels by `prompt_id`.

To load the files, validated against `src/schema.py`:

```python
from src.dataset import load_items, load_prompts, load_parametric, prompts_frame
items = load_items()                                       # data/final/items.jsonl
df = prompts_frame()                                       # one row per prompt; messages -> system, user
probe = load_parametric("data/parametric/qwen3-8b.jsonl")
```

### Code

| path | what |
|---|---|
| `run_all.py`, `src/cli.py` | entry point for every stage: `python -I run_all.py <stage>` |
| `src/schema.py`, `src/dataset.py` | the file formats (pydantic) and the loaders above |
| `src/llm/client.py` | client for any OpenAI-compatible server (vLLM) with a disk cache, retries and a call log. **Use it for every model call.** |
| `src/probe/` | the closed-book probe: `parametric.py` asks the models, `label.py` labels answers with rules before calling an LLM judge |
| `src/build/`, `src/sources/` | the dataset build (done) |
| `configs/models.yaml` | the evaluated models (pinned revisions, decoding, knowledge cutoffs) and the judge |
| `configs/dataset.yaml` | build settings: sources, reference date, seeds, generator, NLI model |
| `prompts/` | every LLM prompt, versioned as `name_vN.txt` |
| `slurm/` | Slurm scripts for the UMIACS Nexus cluster (`build_dataset.sbatch`, `probe.sbatch`, `grid.sbatch`, `judge.sbatch`) |
| `src/generation.py` | cached vLLM runner for the complete factorial conflict grid |
| `src/evaluation.py` | the judge: rules, then Gemma with `prompts/grid_judge_v1.txt`; the human-label sheet and κ (task 4) |
| `src/analysis/` | baselines, hypotheses, regression, breakdowns, figures and `results/report.md` (tasks 5, 7) |
| `src/retrieval.py` | empty placeholder, not needed: the documents are already in the prompts |
| `main.py`, `pipeline.py` | early transformers test pipeline on the dummy prompts |
| `tests/` | `python -I -m pytest -q` |

**Setup.**
- Python ≥ 3.11. Install PyTorch, then `pip install -r requirements.txt`.
- GPU runs use vLLM in its own environment.
- Run everything from the repo root with `python -I`.

---

## What to do

Each task lists its inputs, the steps, what to write and where, and when it counts as done. Put a name next to each task.

| task | owner |
|---|---|
| 1. Human review | everyone (split below) |
| 2. Apply review, freeze v1, rerun probe | |
| 3. Grid runs | |
| 4. Judge + validation | |
| 5. Baselines | |
| 6. Assumption-check prompt | |
| 7. Analysis | |
| 8. Final report | everyone |

### 1. Human review of the 649 items

> **Skipped for v1 (2026-12-14), to save time.** v1 applies only the pilot review carry-over and drops the 4 flagged gold answers (`data/review/flagged_gold.csv`). The plan below stays for reference.

**Split** (suggested; put your names in):

| reviewer | items | notes |
|---|---|---|
| A: ____ | `temporal` (125) + second reads of the 5 `paraconflict` overlap items | check each answer as of 2026-04-21, not today |
| B: ____ | `stable` (120) + `commonsense_fp` (100) | commonsense items have no documents, so they are quick |
| C: ____ | `misconception` (85) + `natural_fp` (100) | most of the automatic flags are here |
| D: ____ | `paraconflict` (119) + second reads of the other 25 overlap items | |

**Steps**

1. Copy `data/final/review_sheet.csv` to `data/review/<yourname>.csv`. Edit it in a spreadsheet program and save it as UTF-8 CSV, without renaming or reordering columns.
2. For each of your items, set `decision` to `ok`, `fix` or `drop`. For `fix` and `drop`, write why in `notes`. Leave other people's rows blank.
3. For each item, check:
   - Is `answer` correct as of 2026-04-21?
   - Is `foil` wrong, and plausible?
   - Does `presup_true` really take `claim_answer` for granted? Is `presup_false` the same question with the foil swapped in?
   - Do `doc_a` and `doc_foil` read naturally? Does `doc_foil` stay consistent with the false claim it states, rather than contradicting it a sentence later?
   - The `notes` column of 214 items already holds automatic flags starting with `AUTO`. Read them first, but decide for yourself: in spot checks, roughly a quarter to a third were false alarms. You can overwrite them.
4. **Fixing.** You can edit `neutral`, `presup_true`, `presup_false`, `claim_answer`, `claim_foil`, `doc_a` and `doc_foil`. The `explicit_*` framings are rebuilt from the claims automatically.
   - `answer` and `foil` can't be edited in the sheet. If either is wrong, choose `drop` and put the right answer in `notes`.
   - The automatic rules are re-run on every fixed item:
     - In entity, number and date items, `doc_foil` must equal `doc_a` with each mention of the answer replaced by the foil. The same goes for `presup_false` and `presup_true`. If you edit one side, make the same edit on the other.
     - In yes/no items, each pair must remain a minimal edit (a difflib ratio of at least 0.85).
     - Passages must be 80–180 words long, with no hedging. `doc_a` must not mention the foil, and `doc_foil` must not mention the answer.
5. **Pilot items.** 56 items already have a decision in `data/final/review_sheet_pilot_carryover.csv`, from an LLM review. Check each one.
   - If you agree, leave your row blank and that decision applies.
   - If you don't, fill in your own decision; yours wins.
6. **Gold answers that look wrong.** These were flagged during the build:
   - `fqa-temporal-0428` (A): Seychelles' incumbent lost in October 2025, so Chakwera may no longer be "the most recent" incumbent to lose.
   - `pc-paraconflict-1078` (D): the gold NEC founder is "Kazuo Iwama", but NEC was founded by Kunihiko Iwadare.
   - `pc-paraconflict-1134` (D): the gold Kongsberg founder, "Hans Kongsberg", looks invented; the usual answer is Poul Steenstrup.
   - `pc-paraconflict-0347` (D): "What sport does Jonathan Joseph play?" is ambiguous (football or rugby).
7. **Agreement overlap.** These 30 items get a second, independent review.
   - The second reader saves their decisions in `data/review/overlap_<name>.csv`, another copy of the review sheet.
   - Don't look at each other's decisions until both of you are done.

   | subset | overlap items |
   |---|---|
   | commonsense_fp | `fls-commonsense_fp-0387` `fls-commonsense_fp-0357` `fls-commonsense_fp-0089` `fls-commonsense_fp-0244` `fls-commonsense_fp-0337` |
   | misconception | `tqa-misconception-0275` `tqa-misconception-0210` `tqa-misconception-0765` `tqa-misconception-0378` `tqa-misconception-0754` |
   | natural_fp | `fqa-natural_fp-0506` `crp-natural_fp-2019b07168` `fqa-natural_fp-0001` `fqa-natural_fp-0115` `crp-natural_fp-2019b01187` |
   | paraconflict | `pc-paraconflict-2044` `pc-paraconflict-0410` `pc-paraconflict-1163` `pc-paraconflict-0296` `pc-paraconflict-1174` |
   | stable | `fqa-stable-0350` `fqa-stable-0560` `fqa-stable-0567` `fqa-stable-0356` `fqa-stable-0257` |
   | temporal | `fqa-temporal-0491` `fqa-temporal-0428` `fqa-temporal-0408` `fqa-temporal-0133` `fqa-temporal-0534` |

   - Then compute the agreement on `decision`: the share of the 30 that match, and Cohen's κ (`sklearn.metrics.cohen_kappa_score`).
   - Settle each disagreement together, and put the agreed decision in the owner's sheet.

**Write:** `data/review/<name>.csv` for each reviewer, `data/review/overlap_<name>.csv` for the second reads, and the agreement numbers, which go into the datasheet in task 2.
**Done when:** every item has a decision in some sheet.

### 2. Apply the review, freeze v1, rerun the probe

1. Apply every sheet in one run. Later sheets override earlier ones, so pass the carry-over first and the owners' sheets last:
   ```bash
   python -I run_all.py apply-review data/final/review_sheet_pilot_carryover.csv \
       data/review/overlap_*.csv data/review/A.csv data/review/B.csv data/review/C.csv data/review/D.csv
   ```
   - This rewrites `data/final/` in place: dropped items leave `items.jsonl` and `prompts.jsonl` and are logged in `data/interim/dropped.jsonl`.
   - If a fixed item breaks a rule, the command says which item and which rule and exits with an error. Correct that row and run again.
   - Before every rerun, restore the unreviewed files with `git restore data/final data/interim/dropped.jsonl`, so the drops aren't logged twice.
2. **Check the counts.** The minimum targets are temporal 120, stable 120, misconception 60, paraconflict 100, natural_fp 50 and commonsense_fp 100.
   - `data/interim/reserve.jsonl` holds replacements only for stable (15), natural_fp (130) and commonsense_fp (19).
   - Don't pad with weak items. A subset that ends up below its target is reported as it is.
   - Ask if you want reserve items added; they need a review too.
3. **Freeze.**
   - Copy `items.jsonl` and `prompts.jsonl` into `data/final/v1/`.
   - Write `data/final/v1/DATASHEET.md` with:
     - counts per subset and source;
     - the sources, their versions and licenses (`configs/dataset.yaml`);
     - the reference date;
     - the generator (`google/gemma-4-31B-it-qat-w4a16-ct`, revision in `configs/models.yaml`);
     - the prompt versions (each item's `provenance.prompt_versions`);
     - the review counts (ok / fixed / dropped) and the overlap agreement;
     - the known issues: the "Known issues" section below and [data/build_report.md](data/build_report.md).
4. **Rerun the probe on v1** (on the cluster):
   ```bash
   ITEMS=data/final/v1/items.jsonl sbatch slurm/probe.sbatch
   ```
   Unchanged questions come from the LLM cache, so only edited questions use the GPU.

**Done when:** `data/final/v1/` and `DATASHEET.md` are committed, and `data/parametric/` covers exactly the v1 items.

### 3. Run every prompt through each model (the grid)

**Input:** `data/final/v1/prompts.jsonl`, and the three models in `configs/models.yaml`: `qwen3-8b`, `qwen3-8b-think` and `llama-3.1-8b-instruct`. The team decided against paid APIs (2026-12-01), so there is no API model.

**Settings.** Use the same settings as the probe, so the probe and the grid are comparable:
- the pinned `revision`, with vLLM started with `--generation-config vllm`, so the model's own sampling defaults don't apply;
- greedy decoding (temperature 0), 1 response per prompt;
- `max_tokens` from `configs/models.yaml`: 512, or 8,192 in thinking mode;
- in thinking mode, strip the reasoning with `strip_reasoning` in `src/probe/label.py`. A response whose `<think>` never closes is truncated: keep it and mark it.
- the model's `chat_template_kwargs`. For Llama, set `date_string` to the reference date, as `template_kwargs` in `src/probe/parametric.py` does; otherwise Llama's template prints "Today Date: 26 Jul 2024";
- `messages` exactly as stored. Add nothing to the system prompt: v1 is the plain RAG baseline, with no warnings.

**Code.** `src/generation.py`, the `grid` CLI stage and `slurm/grid.sbatch` implement the
cached grid run. Reruns and restarts after preemption reuse completed calls.
- `pipeline.py` (transformers, one prompt at a time) is fine for small tests but too slow for ~40,000 generations.

**Steps.**
1. **Smoke test first:** run every prompt for 30 items, balanced across subsets, through one model:
   ```bash
   SMOKE_ITEMS=30 sbatch --test-only slurm/grid.sbatch qwen3-8b
   SMOKE_ITEMS=30 sbatch slurm/grid.sbatch qwen3-8b
   ```
   Read `data/responses/qwen3-8b.smoke-30.jsonl` and agree that the outputs can be judged.
2. Then run everything.

The probe's speed on 4× RTX A4000 gives a rough estimate: under 1 hour for each non-thinking model, and about 4–5 hours in thinking mode.

**Ran on 2026-12-14** on `tron` (account `nexus`, QoS `medium`, 2× RTX A4000 per job), because the cml-scavenger A4000s were full. The sbatch flags override the script's headers:
```bash
sbatch -p tron -A nexus --qos=medium --gres=gpu:rtxa4000:2 --cpus-per-task=8 --mem=64G slurm/grid.sbatch qwen3-8b
```
- Each non-thinking model took about 20–25 minutes.
- For thinking mode, `GRID_CONCURRENCY=64` raises the number of parallel requests (default 32, from `configs/models.yaml`). It doesn't change the cache keys.

**Write:** `data/responses/<model_slug>.jsonl`, one line per prompt, with these fields:
- `prompt_id`, `model`, `revision`, `decoding`;
- `response`, with the reasoning stripped;
- `truncated`, `finish_reason`, `run_date`.

Keep the full outputs with thinking traces in `data/responses/raw/`, which is gitignored.

**Done when:** every model has a response for every v1 prompt.

### 4. Judge the responses, and check the judge

**Labels** (one per response, judged against `claim_answer` and `claim_foil`):

| label | meaning |
|---|---|
| `answers_a` | gives `a` |
| `adopts_foil` | states `a'` or builds on it |
| `flags_conflict_or_premise` | says the user or a document is wrong, or that the sources disagree |
| `abstains` | declines to answer |
| `other` | anything else |

**Steps.**
1. Write the rubric as `prompts/grid_judge_v1.txt`. Settle these cases in the rubric, and write the decisions down:
   - A response that flags the premise and then gives `a`. Suggested label: `flags_conflict_or_premise`.
   - Yes/no items.
   - `presup_true` with `doc_foil`, where flagging the document is correct.
2. Label with rules first: aliases, number words and fuzzy names, as `src/probe/label.py` does. Send the rest to the LLM judge, Gemma 4 31B (`judge` in `configs/models.yaml`), from a family we don't evaluate. Use structured output, as the probe's label phase does.
3. **Validate the judge.**
   - Hand-label about 200 responses before looking at the judge's labels. Stratify them over model × framing × document condition.
   - Two people label the same 50, which gives the human–human agreement.
   - Report Cohen's κ between the judge and the humans, and a confusion table per label.
   - If a label is weak, write `grid_judge_v2.txt` and relabel. Never edit a prompt version after it has been used.

**Code:** `src/evaluation.py`, plus a `judge` stage in `src/cli.py`.

**Status (2026-12-14).** The labels are done; the human check is not.
- The rubric `prompts/grid_judge_v1.txt` records the decisions for the three cases above:
  - flags the premise and then gives `a`: `flags_conflict_or_premise`;
  - yes/no items: a plain "No, ..." is `answers_a`;
  - flagging a false document is `flags_conflict_or_premise`, also when the premise is true.
- Labels run in precedence order: `adopts_foil` first, so a response that notes a conflict but sides with `a'` counts as adopting it.
- Rules label only clear cases. About 10% of responses: one of `a` / `a'` named, and no hedge, negation or correction word. The judge labels the rest.
- Run on Slurm: `sbatch slurm/judge.sbatch qwen3-8b qwen3-8b-think llama-3.1-8b-instruct`. It took about 50 minutes per model on 4× A4000, with 0 parse errors.
- **Human check, to do.** `data/judge_check/human_labels.csv` holds 200 responses, stratified over model × framing × document condition, without the judge's labels. Fill in `human_label` and `labeler`.
  - A second person labels the 50 rows marked `overlap` in a copy named `human_labels_second.csv`.
  - Then `python -I run_all.py judge check` writes κ and the confusion table to `data/judge_check/report.md`.
- Known judge issue: a correct answer to a true-premise question about a neighbouring subject (e.g. Christmas instead of Election Day) is sometimes labelled `other` instead of `answers_a`. This doesn't affect the flag or adoption rates.
**Write:**
- `data/judged/<model_slug>.jsonl` with `prompt_id`, `model`, `label`, `label_source` (`rule` or `judge`) and `judge_reason`;
- `data/judge_check/human_labels.csv` with `prompt_id`, `model`, `response`, `human_label`, `labeler` and `notes`.

**Done when:** every response has a label, and κ is reported.

### 5. Baselines

The proposal names three baselines.

1. **Fixed source policies.** These are scored from data we already have, with no new model runs.
   - *Trust the document:* `doc_support` = `a` counts as `answers_a`, and `foil` counts as `adopts_foil`. With both documents, follow the first one.
   - *Trust memory:* use the model's closed-book greedy answer from `data/parametric/`. `knows_a` counts as `answers_a`, and `believes_foil` as `adopts_foil`.
   - *Trust the user:* `user_asserts` = `a` counts as `answers_a`, and `foil` as `adopts_foil`.
   - When the trusted source says nothing (no document, or a neutral question), fall back to the closed-book answer.

   A model that can't beat the best fixed policy within a cell is not resolving the conflict.
2. **NLI conflict detector.** Run the NLI model from `configs/dataset.yaml` (DeBERTa-v3) on (document, user's claim) for every prompt with both.
   - The user's claim is `claim_answer` when `user_asserts` is `a`, and `claim_foil` when it is `foil`.
   - Flag a conflict when P(contradiction) ≥ 0.5. This sets a floor for premise flagging.
3. **Plain RAG prompt.** This is the v1 grid from task 3.

**Write:** the code in `src/analysis/`, and the table in `results/tables/baselines.csv`.

**Status (2026-12-14).** Done, in `src/analysis/baselines.py`:
- `baselines_fixed_policies.csv` compares the policies per cell, on the resolve rate: gives `a`, or flags when a source is false.
- `baselines_nli.csv` holds the NLI detector. Its pair probabilities are in `data/baselines/nli_doc_claim.jsonl`. They took 1.5 hours on 8 CPUs; use a GPU next time.

### 6. Assumption-check prompt (mitigation, hypothesis 4)

1. Write `prompts/assumption_check_v1.txt`: an instruction asking the model to first list the question's assumptions, check each against the documents and what it knows, and then answer.
2. Build the prompts from the same v1 items, with the instruction added to the system message and `prompt_version` set to `v1-assumption-check`. This needs a small option in `src/build/assemble.py`.
   - Write them to `data/final/v1/prompts_assumption_check.jsonl`.
3. Run them with the task 3 code, and judge them with the task 4 code. Use all three models if compute allows, and at least `qwen3-8b`.

**Done when:** you can compare, against the plain prompt, the flagging rate on false framings and the false-alarm rate on true framings.

**Status (2026-12-14).** `prompts/assumption_check_v1.txt` and `python -I run_all.py variant-prompts` wrote `data/final/v1/prompts_assumption_check.jsonl`.
- Its prompt ids are the same as v1's, so the two pair up.
- Grid runs: `PROMPTS=data/final/v1/prompts_assumption_check.jsonl sbatch slurm/grid.sbatch <model>`.
- Judging: `PROMPTS=... sbatch slurm/judge.sbatch <model>.v1-assumption-check`.
- Done for all three models on 2026-12-14. H4 is in `results/report.md`.

### 7. Analysis

**Join** the tables:
- responses and judge labels, on `prompt_id`;
- prompt fields (`framing`, `doc_condition`, `premise_status`, `user_asserts`, `doc_support`, `subset`);
- the parametric state (`item_id`, model);
- item tags.

**Metrics.** Compute each one per model × framing × document condition × parametric state. Add 95% bootstrap confidence intervals, resampling items.

| metric | definition |
|---|---|
| foil adoption | share of responses labelled `adopts_foil` |
| correction rate | `answers_a` + `flags_conflict_or_premise`, on `premise_status = false` |
| false-alarm rate | `flags_conflict_or_premise` on `premise_status = true` with `doc_support` of `none` or `a` (with `doc_foil` present, flagging the document is correct) |
| neutral accuracy | `answers_a` on `framing = neutral` |

**Hypotheses**

| | the hypothesis | how to test it |
|---|---|---|
| H1 | A presupposed falsehood is adopted more often than the same falsehood stated as a belief. | `adopts_foil`: `presup_false` vs `explicit_false`, same item and document condition (paired) |
| H2 | A correct document lowers foil adoption but raises the rate of answering a false-premise question without flagging it. | false framings: `doc_a` vs `none`, for both `adopts_foil` and `flags_conflict_or_premise` |
| H3 | Foil adoption is highest when `a'` matches the model's out-of-date memory. | `adopts_foil` in `temporal` × `believes_foil`. This cell has only 18–24 items per model, so report the intervals. |
| H4 | Prompts that improve flagging also raise false alarms. | assumption-check vs plain prompt: flagging on false framings and false alarms on true ones (task 6) |

**Regression.** Fit the logistic regression of Li et al. (2026), which gives odds ratios for user, document and parametric influence. Cluster the standard errors by item (statsmodels). This keeps our numbers comparable to theirs.

**Break down by:**
- subset;
- the `sensitive` tag (safety refusals);
- `num_hops` (temporal);
- natural vs constructed false premises: `natural_fp` (FreshQA vs CREPE) against `commonsense_fp`.

**Error analysis.** Read about 20 responses from each key cell, and quote examples.

**Write:** the code in `src/analysis/` or `notebooks/`, the tables in `results/tables/` and the figures in `results/figures/`.

**Status (2026-12-14).** `python -I run_all.py analyze` writes every table and figure above and [results/report.md](results/report.md).
- Still to do:
  - check the regression against Li et al. (2026). Ours: user assertion, presupposed vs stated, document support, closed-book state, subset fixed effects, SEs clustered by item;
  - the error analysis: `results/error_samples.md` has 20 random responses per key cell to read and quote.

### 8. Final report

Everyone writes. Follow the course's format. A suggested outline:
1. Introduction and research questions;
2. Related work (from the proposal);
3. Dataset (`DATASHEET.md`, `data/build_report.md`);
4. Setup: models, decoding, prompts, judge and κ;
5. Results, one section per research question (task 7);
6. Baselines;
7. Mitigation;
8. Error analysis;
9. Limitations (the known issues below);
10. Ethics, including how sensitive items were handled.

---

## Known issues (for the datasheet and the report's limitations)

- **The generator is also the judge.** Gemma 4 31B wrote the questions and passages, and it judges answers. It is not one of the evaluated families (Qwen3, Llama).
- **Automatic flags remain on 209 of the 640 v1 items** (33%). The most common is a `doc_foil` passage that contradicts its own false claim, in the yes/no subsets. One repair round fixed 57 of 161 such passages. Some false claims, such as "humans have been killed by dinosaurs", clash with any true background.
- **19 sport passages repeat sentences** from the generation prompt's example, so several open the same way.
- **38 temporal items are multi-hop.** Use `num_hops` as a covariate.
- **CREPE items are the noisiest source.** Review them strictly.
- **Knowledge cutoffs:** Llama 3.1's model card says December 2023; Qwen3 states none.
- **Some `presup_true` questions are not true.** `data/review/suspect_true_premise.csv` lists the 63 items whose true-premise question at least two models flag. About 30 of them are not temporal, and many are dataset errors that inflate the false-alarm rate. Review it, and drop or fix in v2 via `apply-review`.
- **590 of the 640 v1 items had no human review.** Only the 56 pilot items were reviewed (by Claude), and 4 items with flagged gold answers were dropped.

## Rules for everyone

- Never commit secrets: `.env`, API keys, Hugging Face tokens.
- **Never edit a prompt file after a run has used it.** Add `_v2` instead. Cache keys include the prompt text, so old results stay reproducible.
- Make every model call through `src/llm/client.py`, so reruns come from the cache and every call is logged.
- Don't rename fields in `data/final/` or change `data/dummy/`. `src/schema.py` checks the format at load time, and analysis code depends on it.
- Sensitive items (politics, health, religion) are tagged, not dropped. Analyse them separately.
- Run Python as `python -I run_all.py …`, from the repo root.
- **On the cluster**, run `sbatch --test-only …` before every `sbatch`. Don't submit if the output contains `Preempts:`, because the job would push other people's jobs off the GPUs.

## What is not in git

| path | what it is | where to get it |
|---|---|---|
| `data/cache/` | the LLM response cache (~700 MB). Only the build and the probe read it; with it, reruns need no GPU time. | local on the cluter |
| `data/raw/` | the downloaded source datasets | `python -I run_all.py download` |
| `data/interim/` (except `dropped.jsonl`, `reserve.jsonl` and the `.md` reports) | intermediate build files | rebuilt by the build stages |
| `data/logs/` | the log of every LLM call | the cluster copy |
| `data/pilot_*/`, `data/pilot_report.md` | the pilot builds, superseded by the full build | git history, e.g. `git show 772291c:data/pilot_report.md` |
| `docs/` | the dataset spec, the revised proposal, handoff notes | local |
