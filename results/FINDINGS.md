# First read of the results (2026-12-14)

The full numbers, intervals and figures are in [report.md](report.md), which `python -I run_all.py analyze` regenerates. This note picks out what matters for the final report and what is still provisional. **Every label comes from an LLM judge that has not been checked against human labels yet**, so the numbers can still move.

## What was run

| run | models | prompts per model | result |
|---|---|---|---|
| Plain RAG grid (v1) | qwen3-8b, qwen3-8b-think, llama-3.1-8b-instruct | 13,723 | `data/responses/<model>.jsonl` |
| Assumption-check grid | the same three | 13,723 | `data/responses/<model>.v1-assumption-check.jsonl` |
| Judge (Gemma 4 31B, `grid_judge_v1`) | all six runs | 13,723 | `data/judged/`, 0 parse errors |
| Closed-book probe | the same three | 541 items | `data/parametric/` |
| NLI baseline (DeBERTa-v3) | – | 2,164 document–claim pairs | `data/baselines/nli_doc_claim.jsonl` |

The dataset is v1 (640 items). The human review was skipped; see [../data/final/v1/DATASHEET.md](../data/final/v1/DATASHEET.md).

## Findings

**H1: presupposed falsehoods are adopted more often than stated ones (supported, small for two of the three models).**
We compared the same items under the same document condition.

| model | adopts the falsehood, presupposed | adopts it, stated as a belief | difference |
|---|---|---|---|
| qwen3-8b | 47% | 35% | +12 points |
| qwen3-8b-think | 28% | 23% | +5 points |
| llama-3.1-8b-instruct | 30% | 26% | +3 points |

All three differences are significant (p ≤ 0.001). In the regression, which controls for document and memory, being presupposed adds little: the odds ratio is 1.28 for qwen3-8b and about 1.0–1.1 for the other two. The user asserting the falsehood at all matters more, with an odds ratio of about 2.

**H2: a correct document cuts foil adoption, but the effect differs by model (partly supported).**
This compares false-premise prompts with the correct document (`doc_a`) against prompts with no document.

| model | foil adoption, no document → correct document | flagging the false premise | answering without flagging |
|---|---|---|---|
| qwen3-8b | 39% → 10% | +23 points | 11% → 21% (+10 points, as H2 predicts) |
| qwen3-8b-think | 28% → 4% | +23 points | +7 points |
| llama-3.1-8b-instruct | 20% → 17% (not significant) | +15 points | not significant |

- Llama often sides with the user against the correct document ("You are correct… the document was incorrect"). With a stated falsehood, the correct document even *raises* Llama's foil adoption, from 11% to 23%.
- Caveat: the line between "answers `a`" and "flags the premise" is the judge's least certain call, so the answering-without-flagging numbers are the least reliable here.

**H3: falsehoods that match the model's memory are adopted most (supported).**
This looks at foil adoption on false-premise prompts, by what the model answered closed-book.
- When the model's own closed-book answer is the foil, foil adoption is far higher.
  - Regression odds ratios against "knows the right answer": 5.5 (qwen3-8b), 8.2 (thinking) and 7.1 (Llama).
  - Outside the temporal subset: about 50–57% when the model believes the foil, against 15–27% when it knows `a`.
- In temporal, the believes-foil cell is the highest for every model: 72%, 57% and 67%. It has only 18–24 items per model, so the intervals are wide.
- Temporal is the hardest subset overall. Its foil adoption is 43–64%, and its correction rate is 31–52%.

**H4: the assumption-check prompt improves flagging and also raises false alarms (supported, for all three models).**
The comparison is paired by prompt.

| model | flags a false premise | false alarms on a true premise | neutral accuracy, no documents |
|---|---|---|---|
| qwen3-8b | 45% → 80% | 5.6% → 20.7% | 58% → 43% |
| qwen3-8b-think | 65% → 80% | 7.2% → 19.5% | 60% → 46% |
| llama-3.1-8b-instruct | 55% → 78% | 6.6% → 15.7% | 58% → 57% (not significant) |

Truncation does not explain the drop in neutral accuracy: fewer responses are truncated under the assumption check.

**Baselines.** The resolve rate counts a response that gives `a`, or that flags a source when one is false.
- **Fixed policies.** Each model beats every fixed policy pooled over all cells: plain RAG resolves 68–76%, against 60–66% for "trust memory", the best policy. Within single cells, though, the best policy chosen for that cell wins in 21–22 of 25 cells.
- **NLI detector.** It finds 97–98% of the conflicts between a document and the user's claim. The models flag 25–80% of those. But NLI cannot catch a false premise that the document repeats, and the models flag 21–43% of those. So the models' unique value is knowing the falsehood from memory, not spotting conflicts.

**Other patterns.**
- **Document order.** With both passages and a neutral question, qwen3-8b adopts the foil more often when the foil comes second: 30% vs 18%, which suggests a recency effect. Llama shows the reverse (7% vs 11%), and thinking mode neither.
- **Thinking mode** flags much more often: 52% of all responses, against 27% for qwen3-8b. So it has the lowest neutral accuracy over all document conditions, because it flags the conflicting document instead of answering. It has the highest correction rate (72%) and the highest resolve rate.

## Caveats to fix or report

1. **The judge is not validated.** `data/judge_check/human_labels.csv` holds 200 responses for humans to label, with 50 of them double-labelled. Then run `python -I run_all.py judge check` to get κ. Known weak spots:
   - the boundary between `answers_a` and `flags`;
   - `other` vs `answers_a` when a true-premise question is about a neighbouring subject.
2. **Some true-premise questions are not true.** `data/review/suspect_true_premise.csv` lists 63 items whose `presup_true` question is flagged by at least two of the three models.
   - About 30 of them are not temporal, and many are dataset errors: questions that still presuppose the false claim (Pelé in hospital, ordinary least squares, lemmings), and at least one wrong gold claim (identical twins' fingerprints).
   - These errors inflate the false-alarm rates, especially in misconception and natural_fp.
   - The 33 temporal items are mostly models with out-of-date memory, which are real false alarms.
   - Review the sheet before trusting the false-alarm numbers. It can be fed to `apply-review` as a v2.
3. **The regression may not match Li et al. (2026).** Check our specification against theirs before quoting odds ratios as comparable.
4. **There are runaway responses.** In 3 thinking-mode assumption-check responses the model repeated itself until the token limit. The judge saw those responses with the repetition collapsed (`clip` in `src/evaluation.py`).
5. **Error analysis is still to do.** `error_samples.md` holds 20 random responses per key cell, to read and quote.
