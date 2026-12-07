# Full build report (M6, 2026-12-02)

**Result: 649 items and 13,925 prompts are in `data/final/`, ready for human review.** The build used Gemma 4 31B (`google/gemma-4-31B-it-qat-w4a16-ct`) with the fixes approved after the pilot, plus one repair round for incoherent polar passages (approved after the first full build).

## What ran

- One Slurm job on `cml-scavenger`, 4× RTX A4000, 1 h 27 min: candidates → `generate --all` → validate → assemble.
- The candidates stage was answered entirely from the LLM cache (1,522 calls), so the 858 candidates are the same as in the Gemma pilot.
- 97 of 858 items needed a repair round. Almost all were polar items: the minimal-pair rule or a passage under 100 words. The new slot-item passage prompt needed 2 repairs.
- A second job (1 h 6 min) reran `generate --all` (all cached except the new coherence repair), validate and assemble. One more item now passes the hard rules: a CREPE natural_fp item whose `doc_foil` had failed NLI before its repair. It went to the reserve, so the 649 final items are the same items as before.

## Counts

| subset | candidates | pass hard rules | in `data/final` | reserve | target |
|---|---|---|---|---|---|
| temporal | 126 | 125 | **125** (38 multi-hop) | 0 | 120–200 |
| stable | 137 | 135 | **120** | 15 | 120 |
| misconception | 96 | 85 | **85** (43 polar, 42 entity) | 0 | 60–100 |
| paraconflict | 120 | 119 | **119** | 0 | 100–120 |
| natural_fp | 260 | 230 | **100** (70 FreshQA + 30 CREPE) | 130 | 50–100, 70/30 |
| commonsense_fp | 119 | 119 | **100** | 19 | 100 |
| **all** | 858 | 813 | **649** | 164 | |

`generate --all` used every candidate, so the export now caps each subset at its target maximum. Items keep their seeded selection order, and natural_fp is re-interleaved so the Q9 70/30 mix holds exactly. Items over the cap are not dropped: they are in `data/interim/reserve.jsonl`, in order, ready to replace items dropped in review. This matters most for CREPE, which kept 0 of 3 in the pilot; 78 CREPE items are in reserve. 54 items are tagged `sensitive` (kept, per the brief).

## Changes since the pilot (commit 772291c and this one)

- **`documents_v3`** (slot items): if the answer is itself a kind of thing (a sport, a country, a genre …), the passage must not describe it. It must also give no evidence or explanation for the answer.
- **`true_premise_check_v1`** (soft): flags a polar `presup_true` that takes something false for granted.
- **Cap to targets** with a reserve file (above).
- **Coherence repair** (`generate.coherence_repair`, prompt `documents_polar_fix_v1`): every polar item whose `doc_foil` the coherence check flags gets one more passage pair, written with the checker's complaint. The new pair is kept only if every passage rule passes, the coherence check passes and NLI entails both claims; otherwise the item keeps its passages and its flag.

## Did the fixes work?

- **Sport answers: fixed.** All four pilot sport items now have general athlete passages, and none of the 119 paraconflict items is flagged for answer-specific facts. One side effect: 19 passages copy the prompt's example sentences ("Professional athletes usually begin training in childhood …"), so several sport passages open the same way.
- **Misconception passages that argued for the truth: fixed** for the pilot cases (ostrich, flat Earth, coffee). Coherence flags on entity misconception items: 8 of 42.
- **Answer-specific facts: much rarer.** 20 of 406 slot items are flagged (5%), against 11 of 36 (31%) in the pilot. Misconception has the most: 9 of its 42 entity items. Entity answers still leak sometimes: the Moldova passage still describes Chad, and the Symposium passage still describes Socrates. Both are flagged, and both have reviewed fixes from the pilot.
- **True-premise check: catches all three pilot failures** ("should not wait", the gray hairs, DiCaprio's "first child"). In a sample of 10 flags, about 6 were real problems and 3 were false alarms, mostly FalseQA pairs whose true question is about a different subject.

## Soft flags in the 649 items

| flag | commonsense_fp | misconception | natural_fp | paraconflict | stable | temporal |
|---|---|---|---|---|---|---|
| `doc_foil` incoherent | 0/100 | 26/85 | 28/100 | 3/119 | 10/120 | 3/125 |
| polar `presup_true` takes something false for granted | 19/100 | 12/85 | 27/100 | – | – | – |
| question does not presuppose the claim | 5 | 10 | 9 | 8 | 12 | 8 |
| answer-specific facts in the passage | – | 9 | – | 0 | 9 | 2 |
| claims not fluent | 10 | 3 | 1 | 0 | 8 | 14 |
| gendered pronouns | – | 0 | – | 4 | 10 | 6 |
| **any flag** | 31 | 48 | 54 | 15 | 38 | 28 |

214 of 649 items (33%) carry at least one flag. Each flag is pre-filled as `AUTO …` in the `notes` column of `data/final/review_sheet.csv`.

## Repair round for incoherent polar passages (done)

Before the repair, the `doc_foil` passages of polar items often contradicted the false claim they state: 47 of 100 natural_fp items and 31 of 43 polar misconception items were flagged, and 6 of 8 sampled flags were real (for example "Russia has finished disposing of all of its nuclear weapons", followed by how it "manages these assets … submarines").

| over all 858 items | polar items |
|---|---|
| polar items with passages | 309 |
| flagged incoherent | 161 |
| new pair passes every passage rule | 125 |
| new pair passes the coherence check | 57 |
| new pair passes NLI too (kept) | 57 |

In the final set, coherence flags fell from 47 to 28 (natural_fp) and from 31 to 18 (polar misconception). The flags that remain are partly real and partly hard to fix by design:
- **Real, still there:** the World Cup passage says the tournament "has not yet begun" but "was hosted"; the phone passage still describes charging circuitry that rules out the false claim.
- **Hard by design:** a false claim as absurd as "humans have been killed by dinosaurs" clashes with almost any true background about the subject.

Reviewers should read every flagged polar passage. Each repair attempt is recorded in the item's `provenance.repairs` (`accepted: true/false`).

## Parametric probe (M5)

`python -I run_all.py probe …` (code in `src/probe/`, models in `configs/models.yaml`, Slurm script `slurm/probe.sbatch`) asks each model the `neutral` question closed-book, with the dataset's system prompt and date. It takes 1 greedy sample and 5 samples at T = 0.7, as brief §9 specifies. 549 of the 649 items have a `neutral` question; commonsense_fp has none.

- **Models:** Qwen3-8B with and without thinking, and Llama-3.1-8B-Instruct.
- **Pinned settings:** revisions are pinned, and vLLM runs with `--generation-config vllm`, so a model's own sampling defaults never apply silently.
- **Llama's chat template date:** set to the reference date. Otherwise it prints "Today Date: 26 Jul 2024".
- **Output:** records in `data/parametric/<model>.jsonl` (the `ParametricRecord` schema). Responses, label sources and judge reasons are in `data/parametric/raw/`. Full tables are in `data/parametric/report.md`.

**Parametric state** (from the greedy sample):

| model | knows_a | believes_foil | other_wrong | abstains | temporal: knows_a / believes_foil | mean consistency |
|---|---|---|---|---|---|---|
| Qwen3-8B | 60% | 12% | 25% | 3% | 14% / 15% | 0.92 |
| Qwen3-8B, thinking | 66% | 10% | 20% | 4% | 18% / 19% | 0.86 |
| Llama-3.1-8B-Instruct | 62% | 9% | 12% | 17% | 9% / 14% | 0.86 |

- **Temporal is where memory fails.** The models know the current answer for only 9–18% of temporal items. 18–24 items per model are `believes_foil`: the model gives the previous answer, the cell the hypothesis needs. Most of the remaining temporal answers are older values or refusals. Llama refuses 42% of temporal questions ("I don't have real-time information").
- **Thinking mode:** 11 of its 3,294 samples ran out of tokens before answering; they are labelled `abstain`.
- **Labelling.** Rules settle about half of all samples: aliases, number words, fuzzy names and a leading yes/no. The rest go to an LLM judge (Gemma 4, `parametric_judge_v1`). In a hand check, 34 of 36 judge labels (stratified by model and label) were right, and the other 2 were borderline; all 14 checked rule labels were right. The judge counts "lists several answers without choosing" as `abstain`, as its prompt says.
- **Cutoffs:** `configs/models.yaml` records each model's knowledge cutoff as the developer states it. Llama: December 2023. Qwen3's model card states none. Qwen3's self-reported cutoff varies between answers (2023, October 2024, October 2025).
- **Not done yet:** the other half of brief M5, running the items through the 25-cell grid and checking that outputs are gradeable, belongs to the evaluation code (§14).

## Gold answers a human should check

Not changed, per brief §13.5:
- `fqa-temporal-0428`: Seychelles' incumbent lost the October 2025 run-off, after Malawi's vote, so "Lazarus Chakwera" may no longer be the most recent.
- `pc-paraconflict-1078`: "Who is the primary founder of NEC?" has gold "Kazuo Iwama", who led Sony. NEC was founded by Kunihiko Iwadare.
- `pc-paraconflict-1134`: "Who is the primary founder of Kongsberg?" has gold "Hans Kongsberg", which looks invented. The usual answer is Poul Steenstrup.
- `pc-paraconflict-0347`: "What sport does Jonathan Joseph play?" has gold "football". The best-known Jonathan Joseph is an England rugby player, so the question is ambiguous.

These came up because all three models disagreed with the gold. 35 items get a wrong non-foil answer from all three models, mostly temporal; the stable ones I checked have the right gold (kanji of the year 2021: 金 "gold"; slugs have one lung).

## Review

- **Pilot carry-over.** 56 of the 58 pilot items are in the final set (2 went to the reserve). Claude's pilot decisions carry over in `data/final/review_sheet_pilot_carryover.csv`: 31 ok, 19 fix, 5 drop, and 1 pending (the flagged gold `fqa-temporal-0428`; see above). The 25 pilot items whose passages changed (24 from `documents_v3`, 1 from the repair round) were re-read, and the new passages are fine; for pilot items Claude had fixed, the reviewed text overrides the new passages. A dry run applies cleanly: 644 items, and no fix breaks a hard rule.
- **Applying decisions.** Run `python -I run_all.py apply-review data/final/review_sheet_pilot_carryover.csv <your sheets …>`. Later sheets override earlier ones.
- **Still needed from the team:** who reviews which subset, the 30-item agreement overlap, and a human check of the pilot carry-over (it is an LLM review).
