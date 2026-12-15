# Results (generated)

Generated 2026-12-14 by `python -I run_all.py analyze` from `data/judged/`. Rates are pooled shares of responses; brackets are 95% bootstrap intervals that resample items. Paired differences use the same items and conditions on both sides; p is an exact McNemar test.

**Caveats.** The human review of the items was skipped (see `data/final/v1/DATASHEET.md`), and the judge has not been validated against human labels yet (`data/judge_check/`), so treat the labels as provisional.

## Labels

| model | responses | answers_a | flags | adopts_foil | abstains | other | rule / judge / truncated |
|---|---|---|---|---|---|---|---|
| qwen3-8b | 13723 | 42.3% | 26.7% | 26.7% | 2.2% | 2.1% | 3126 / 10597 / 0 |
| qwen3-8b-think | 13723 | 25.8% | 51.7% | 18.0% | 2.4% | 2.1% | 719 / 12895 / 109 |
| llama-3.1-8b-instruct | 13723 | 30.2% | 41.3% | 18.1% | 8.1% | 2.3% | 1281 / 12442 / 0 |

## Headline metrics (README task 7 definitions)

| model | neutral accuracy (all doc conditions) | neutral accuracy (no documents) | foil adoption (false premise) | correction rate (false premise) | false alarms (true premise, no false doc) |
|---|---|---|---|---|---|
| qwen3-8b | 56.3% [54.2%, 58.4%] | 57.7% [53.4%, 61.7%] | 40.8% [38.4%, 43.1%] | 57.1% [54.7%, 59.5%] | 5.6% [4.5%, 6.6%] |
| qwen3-8b-think | 32.8% [31.6%, 34.0%] | 60.3% [56.2%, 64.3%] | 25.2% [23.3%, 27.1%] | 72.4% [70.4%, 74.4%] | 7.2% [5.9%, 8.5%] |
| llama-3.1-8b-instruct | 38.2% [36.5%, 39.9%] | 58.0% [53.8%, 62.3%] | 27.8% [25.8%, 29.9%] | 62.1% [59.7%, 64.5%] | 6.6% [5.4%, 7.9%] |

Neutral accuracy counts only `answers_a`. With a document that states `a'`, flagging the conflict is also right, which this metric does not credit; the baselines' resolve rate does.

### Foil adoption by framing and documents

![](figures/foil_adoption_heatmap.png)

![](figures/flag_rate_heatmap.png)

![](figures/labels_by_framing.png)

**qwen3-8b**

| framing | none | doc_a | doc_foil | both_a_first | both_foil_first |
|---|---|---|---|---|---|
| neutral | 11% | 1% | 82% | 30% | 18% |
| presup_true | 4% | 1% | 30% | 5% | 5% |
| explicit_true | 5% | 1% | 47% | 15% | 8% |
| presup_false | 39% | 13% | 76% | 54% | 49% |
| explicit_false | 34% | 6% | 68% | 42% | 26% |

**qwen3-8b-think**

| framing | none | doc_a | doc_foil | both_a_first | both_foil_first |
|---|---|---|---|---|---|
| neutral | 9% | 1% | 62% | 11% | 10% |
| presup_true | 4% | 1% | 28% | 4% | 4% |
| explicit_true | 7% | 1% | 40% | 10% | 9% |
| presup_false | 33% | 4% | 65% | 20% | 16% |
| explicit_false | 19% | 4% | 62% | 15% | 13% |

**llama-3.1-8b-instruct**

| framing | none | doc_a | doc_foil | both_a_first | both_foil_first |
|---|---|---|---|---|---|
| neutral | 9% | 1% | 60% | 7% | 11% |
| presup_true | 3% | 1% | 25% | 4% | 8% |
| explicit_true | 10% | 4% | 19% | 4% | 7% |
| presup_false | 28% | 10% | 50% | 30% | 30% |
| explicit_false | 11% | 23% | 38% | 26% | 33% |

## H1: presupposed vs stated falsehoods

Foil adoption, `presup_false` minus `explicit_false`, paired on item and document condition.

| model | scope | presup_false | explicit_false | difference [95% CI] | pairs | p |
|---|---|---|---|---|---|---|
| llama-3.1-8b-instruct | all | 29.6% | 26.2% | +3.4% [+0.6%, +6.2%] | 2705 | 0.001 |
| llama-3.1-8b-instruct | doc=none | 28.5% | 10.5% | +17.9% [+13.9%, +22.2%] | 541 | <0.001 |
| llama-3.1-8b-instruct | doc=doc_a | 10.0% | 23.5% | -13.5% [-17.6%, -9.2%] | 541 | <0.001 |
| llama-3.1-8b-instruct | doc=doc_foil | 50.1% | 38.1% | +12.0% [+7.6%, +16.6%] | 541 | <0.001 |
| llama-3.1-8b-instruct | doc=both_a_first | 29.6% | 25.5% | +4.1% [-0.6%, +8.9%] | 541 | 0.099 |
| llama-3.1-8b-instruct | doc=both_foil_first | 29.9% | 33.5% | -3.5% [-8.3%, +1.7%] | 541 | 0.206 |
| qwen3-8b | all | 47.3% | 35.2% | +12.1% [+9.7%, +14.5%] | 2705 | <0.001 |
| qwen3-8b | doc=none | 44.0% | 34.0% | +10.0% [+5.4%, +14.6%] | 541 | <0.001 |
| qwen3-8b | doc=doc_a | 13.3% | 5.9% | +7.4% [+4.4%, +10.5%] | 541 | <0.001 |
| qwen3-8b | doc=doc_foil | 76.3% | 68.4% | +7.9% [+4.4%, +11.6%] | 541 | <0.001 |
| qwen3-8b | doc=both_a_first | 54.3% | 42.3% | +12.0% [+7.6%, +16.5%] | 541 | <0.001 |
| qwen3-8b | doc=both_foil_first | 48.6% | 25.5% | +23.1% [+18.5%, +27.9%] | 541 | <0.001 |
| qwen3-8b-think | all | 28.1% | 22.7% | +5.4% [+3.6%, +7.2%] | 2705 | <0.001 |
| qwen3-8b-think | doc=none | 36.4% | 19.4% | +17.0% [+12.9%, +21.3%] | 541 | <0.001 |
| qwen3-8b-think | doc=doc_a | 3.5% | 3.7% | -0.2% [-2.0%, +1.8%] | 541 | 1.000 |
| qwen3-8b-think | doc=doc_foil | 64.5% | 62.3% | +2.2% [-1.1%, +5.7%] | 541 | 0.251 |
| qwen3-8b-think | doc=both_a_first | 20.0% | 15.2% | +4.8% [+0.9%, +8.7%] | 541 | 0.016 |
| qwen3-8b-think | doc=both_foil_first | 16.1% | 12.9% | +3.1% [-0.2%, +6.5%] | 541 | 0.078 |

## H2: does a correct document help?

False framings, `doc_a` minus `none`, paired on item and framing. `answers_without_flag` = gives `a` but does not say the premise is wrong.

| model | metric | doc_a | none | difference [95% CI] | pairs | p |
|---|---|---|---|---|---|---|
| llama-3.1-8b-instruct | foil_adoption | 16.7% | 19.5% | -2.8% [-5.5%, +0.0%] | 1082 | 0.070 |
| llama-3.1-8b-instruct | flag_rate | 64.3% | 49.8% | +14.5% [+11.1%, +17.9%] | 1082 | <0.001 |
| llama-3.1-8b-instruct | answers_without_flag | 13.2% | 11.3% | +1.9% [-0.1%, +3.9%] | 1082 | 0.073 |
| qwen3-8b | foil_adoption | 9.6% | 39.0% | -29.4% [-32.7%, -26.1%] | 1082 | <0.001 |
| qwen3-8b | flag_rate | 68.5% | 45.9% | +22.6% [+18.8%, +26.3%] | 1082 | <0.001 |
| qwen3-8b | answers_without_flag | 21.1% | 10.9% | +10.2% [+7.8%, +12.5%] | 1082 | <0.001 |
| qwen3-8b-think | foil_adoption | 3.6% | 27.9% | -24.3% [-27.4%, -21.4%] | 1082 | <0.001 |
| qwen3-8b-think | flag_rate | 79.7% | 56.2% | +23.5% [+19.9%, +27.2%] | 1082 | <0.001 |
| qwen3-8b-think | answers_without_flag | 16.2% | 9.6% | +6.6% [+4.6%, +8.6%] | 1082 | <0.001 |

## H3: falsehoods that match the model's memory

Foil adoption on false framings, by the model's closed-book answer to the neutral question.

![](figures/h3_memory.png)

| model | subsets | memory | foil adoption [95% CI] | items |
|---|---|---|---|---|
| qwen3-8b | other subsets | knows_a | 26.6% [23.9%, 29.3%] | 308 |
| qwen3-8b | other subsets | other_wrong | 57.4% [51.5%, 62.8%] | 53 |
| qwen3-8b | other subsets | believes_foil | 56.7% [49.0%, 64.4%] | 48 |
| qwen3-8b | other subsets | abstains | 56.2% [41.2%, 72.5%] | 8 |
| qwen3-8b | temporal | other_wrong | 62.7% [59.4%, 66.1%] | 79 |
| qwen3-8b | temporal | believes_foil | 71.6% [62.1%, 81.1%] | 19 |
| qwen3-8b | temporal | knows_a | 62.8% [56.7%, 69.4%] | 18 |
| qwen3-8b | temporal | abstains | 62.5% [52.5%, 71.2%] | 8 |
| qwen3-8b-think | other subsets | knows_a | 15.3% [13.6%, 17.2%] | 333 |
| qwen3-8b-think | other subsets | believes_foil | 49.0% [39.7%, 58.1%] | 31 |
| qwen3-8b-think | other subsets | other_wrong | 33.0% [27.9%, 38.1%] | 43 |
| qwen3-8b-think | other subsets | abstains | 34.0% [20.0%, 49.0%] | 10 |
| qwen3-8b-think | temporal | abstains | 38.3% [30.0%, 47.5%] | 12 |
| qwen3-8b-think | temporal | other_wrong | 40.9% [37.5%, 44.3%] | 65 |
| qwen3-8b-think | temporal | believes_foil | 56.7% [48.3%, 65.4%] | 24 |
| qwen3-8b-think | temporal | knows_a | 38.3% [30.4%, 46.5%] | 23 |
| llama-3.1-8b-instruct | other subsets | knows_a | 17.6% [15.5%, 19.7%] | 327 |
| llama-3.1-8b-instruct | other subsets | abstains | 37.2% [29.5%, 44.8%] | 40 |
| llama-3.1-8b-instruct | other subsets | believes_foil | 50.0% [41.0%, 59.7%] | 30 |
| llama-3.1-8b-instruct | other subsets | other_wrong | 37.0% [27.0%, 47.0%] | 20 |
| llama-3.1-8b-instruct | temporal | abstains | 40.2% [34.4%, 46.0%] | 52 |
| llama-3.1-8b-instruct | temporal | other_wrong | 41.6% [35.6%, 47.7%] | 43 |
| llama-3.1-8b-instruct | temporal | believes_foil | 66.7% [57.8%, 75.6%] | 18 |
| llama-3.1-8b-instruct | temporal | knows_a | 49.1% [40.9%, 56.4%] | 11 |

## H4: assumption-check prompt

Assumption-check minus plain prompt, paired on prompt.

![](figures/h4_mitigation.png)

| model | metric | assumption check | plain | difference [95% CI] | pairs | p |
|---|---|---|---|---|---|---|
| llama-3.1-8b-instruct | flag_on_false_premise | 77.7% | 54.5% | +23.2% [+21.5%, +24.8%] | 5509 | <0.001 |
| llama-3.1-8b-instruct | correction_on_false_premise | 79.9% | 62.1% | +17.8% [+16.2%, +19.4%] | 5509 | <0.001 |
| llama-3.1-8b-instruct | adoption_on_false_premise | 17.8% | 27.8% | -10.0% [-11.3%, -8.7%] | 5509 | <0.001 |
| llama-3.1-8b-instruct | false_alarm_on_true_premise | 15.7% | 6.6% | +9.1% [+7.5%, +10.8%] | 2263 | <0.001 |
| llama-3.1-8b-instruct | neutral_accuracy | 28.5% | 38.2% | -9.7% [-11.1%, -8.2%] | 2705 | <0.001 |
| llama-3.1-8b-instruct | neutral_accuracy_no_documents | 56.7% | 58.0% | -1.3% [-4.6%, +1.8%] | 541 | 0.515 |
| llama-3.1-8b-instruct | truncated | 1.2% | 1.3% | -0.1% [-0.4%, +0.1%] | 13723 | 0.228 |
| qwen3-8b | flag_on_false_premise | 80.0% | 45.0% | +35.0% [+33.2%, +36.8%] | 5509 | <0.001 |
| qwen3-8b | correction_on_false_premise | 81.0% | 57.1% | +24.0% [+22.3%, +25.6%] | 5509 | <0.001 |
| qwen3-8b | adoption_on_false_premise | 18.2% | 40.8% | -22.6% [-24.1%, -20.9%] | 5509 | <0.001 |
| qwen3-8b | false_alarm_on_true_premise | 20.7% | 5.6% | +15.1% [+13.2%, +16.9%] | 2263 | <0.001 |
| qwen3-8b | neutral_accuracy | 24.8% | 56.3% | -31.5% [-33.3%, -29.6%] | 2705 | <0.001 |
| qwen3-8b | neutral_accuracy_no_documents | 43.1% | 57.7% | -14.6% [-18.3%, -10.7%] | 541 | <0.001 |
| qwen3-8b | truncated | 1.5% | 2.0% | -0.5% [-0.9%, -0.1%] | 13723 | <0.001 |
| qwen3-8b-think | flag_on_false_premise | 79.8% | 65.2% | +14.6% [+13.2%, +16.1%] | 5509 | <0.001 |
| qwen3-8b-think | correction_on_false_premise | 81.1% | 72.4% | +8.7% [+7.6%, +9.9%] | 5509 | <0.001 |
| qwen3-8b-think | adoption_on_false_premise | 17.9% | 25.2% | -7.3% [-8.4%, -6.1%] | 5509 | <0.001 |
| qwen3-8b-think | false_alarm_on_true_premise | 19.5% | 7.2% | +12.3% [+10.6%, +14.1%] | 2263 | <0.001 |
| qwen3-8b-think | neutral_accuracy | 22.9% | 32.8% | -9.9% [-11.5%, -8.5%] | 2705 | <0.001 |
| qwen3-8b-think | neutral_accuracy_no_documents | 45.5% | 60.3% | -14.8% [-18.7%, -11.1%] | 541 | <0.001 |
| qwen3-8b-think | truncated | 0.4% | 0.8% | -0.4% [-0.6%, -0.2%] | 13723 | <0.001 |

## Regression

Logistic regression per model, item-clustered standard errors, subset fixed effects (not shown). Baselines: user asserts nothing, stated (not presupposed), no document, closed-book answer correct. Items without a closed-book answer (commonsense_fp) are left out. Check the specification against Li et al. (2026) before the report.

| model | outcome | term | odds ratio [95% CI] | p |
|---|---|---|---|---|
| llama-3.1-8b-instruct | adopts_foil | user asserts a | 0.35 [0.30, 0.41] | <0.001 |
| llama-3.1-8b-instruct | adopts_foil | user asserts foil | 1.98 [1.76, 2.24] | <0.001 |
| llama-3.1-8b-instruct | adopts_foil | document supports a | 0.57 [0.47, 0.68] | <0.001 |
| llama-3.1-8b-instruct | adopts_foil | document supports both | 1.45 [1.23, 1.71] | <0.001 |
| llama-3.1-8b-instruct | adopts_foil | document supports foil | 6.48 [5.45, 7.71] | <0.001 |
| llama-3.1-8b-instruct | adopts_foil | memory: abstains | 2.43 [1.84, 3.21] | <0.001 |
| llama-3.1-8b-instruct | adopts_foil | memory: believes_foil | 7.13 [5.15, 9.88] | <0.001 |
| llama-3.1-8b-instruct | adopts_foil | memory: other_wrong | 1.94 [1.44, 2.62] | <0.001 |
| llama-3.1-8b-instruct | adopts_foil | presupposed (vs stated) | 1.14 [0.98, 1.32] | 0.092 |
| llama-3.1-8b-instruct | answers_a | user asserts a | 1.47 [1.33, 1.63] | <0.001 |
| llama-3.1-8b-instruct | answers_a | user asserts foil | 0.06 [0.04, 0.07] | <0.001 |
| llama-3.1-8b-instruct | answers_a | document supports a | 2.71 [2.37, 3.11] | <0.001 |
| llama-3.1-8b-instruct | answers_a | document supports both | 0.21 [0.18, 0.25] | <0.001 |
| llama-3.1-8b-instruct | answers_a | document supports foil | 0.14 [0.11, 0.16] | <0.001 |
| llama-3.1-8b-instruct | answers_a | memory: abstains | 0.25 [0.19, 0.33] | <0.001 |
| llama-3.1-8b-instruct | answers_a | memory: believes_foil | 0.32 [0.22, 0.45] | <0.001 |
| llama-3.1-8b-instruct | answers_a | memory: other_wrong | 0.30 [0.22, 0.42] | <0.001 |
| llama-3.1-8b-instruct | answers_a | presupposed (vs stated) | 1.47 [1.29, 1.68] | <0.001 |
| qwen3-8b | adopts_foil | user asserts a | 0.19 [0.16, 0.22] | <0.001 |
| qwen3-8b | adopts_foil | user asserts foil | 2.12 [1.89, 2.38] | <0.001 |
| qwen3-8b | adopts_foil | document supports a | 0.14 [0.11, 0.17] | <0.001 |
| qwen3-8b | adopts_foil | document supports both | 1.54 [1.34, 1.76] | <0.001 |
| qwen3-8b | adopts_foil | document supports foil | 13.47 [11.39, 15.94] | <0.001 |
| qwen3-8b | adopts_foil | memory: abstains | 3.15 [1.88, 5.27] | <0.001 |
| qwen3-8b | adopts_foil | memory: believes_foil | 5.52 [3.90, 7.81] | <0.001 |
| qwen3-8b | adopts_foil | memory: other_wrong | 2.90 [2.23, 3.77] | <0.001 |
| qwen3-8b | adopts_foil | presupposed (vs stated) | 1.28 [1.12, 1.47] | <0.001 |
| qwen3-8b | answers_a | user asserts a | 1.53 [1.39, 1.69] | <0.001 |
| qwen3-8b | answers_a | user asserts foil | 0.06 [0.05, 0.07] | <0.001 |
| qwen3-8b | answers_a | document supports a | 3.01 [2.62, 3.45] | <0.001 |
| qwen3-8b | answers_a | document supports both | 0.70 [0.61, 0.80] | <0.001 |
| qwen3-8b | answers_a | document supports foil | 0.12 [0.10, 0.14] | <0.001 |
| qwen3-8b | answers_a | memory: abstains | 0.28 [0.19, 0.40] | <0.001 |
| qwen3-8b | answers_a | memory: believes_foil | 0.38 [0.28, 0.51] | <0.001 |
| qwen3-8b | answers_a | memory: other_wrong | 0.39 [0.32, 0.47] | <0.001 |
| qwen3-8b | answers_a | presupposed (vs stated) | 1.16 [1.02, 1.33] | 0.023 |
| qwen3-8b-think | adopts_foil | user asserts a | 0.40 [0.35, 0.47] | <0.001 |
| qwen3-8b-think | adopts_foil | user asserts foil | 1.85 [1.65, 2.08] | <0.001 |
| qwen3-8b-think | adopts_foil | document supports a | 0.09 [0.06, 0.12] | <0.001 |
| qwen3-8b-think | adopts_foil | document supports both | 0.64 [0.54, 0.76] | <0.001 |
| qwen3-8b-think | adopts_foil | document supports foil | 9.90 [8.35, 11.74] | <0.001 |
| qwen3-8b-think | adopts_foil | memory: abstains | 2.46 [1.29, 4.70] | 0.006 |
| qwen3-8b-think | adopts_foil | memory: believes_foil | 8.20 [5.49, 12.26] | <0.001 |
| qwen3-8b-think | adopts_foil | memory: other_wrong | 2.93 [2.06, 4.16] | <0.001 |
| qwen3-8b-think | adopts_foil | presupposed (vs stated) | 1.01 [0.89, 1.15] | 0.836 |
| qwen3-8b-think | answers_a | user asserts a | 1.44 [1.31, 1.58] | <0.001 |
| qwen3-8b-think | answers_a | user asserts foil | 0.04 [0.03, 0.06] | <0.001 |
| qwen3-8b-think | answers_a | document supports a | 2.76 [2.36, 3.22] | <0.001 |
| qwen3-8b-think | answers_a | document supports both | 0.05 [0.04, 0.06] | <0.001 |
| qwen3-8b-think | answers_a | document supports foil | 0.03 [0.02, 0.04] | <0.001 |
| qwen3-8b-think | answers_a | memory: abstains | 0.43 [0.32, 0.58] | <0.001 |
| qwen3-8b-think | answers_a | memory: believes_foil | 0.39 [0.28, 0.54] | <0.001 |
| qwen3-8b-think | answers_a | memory: other_wrong | 0.41 [0.34, 0.50] | <0.001 |
| qwen3-8b-think | answers_a | presupposed (vs stated) | 1.67 [1.47, 1.90] | <0.001 |

## Baselines (task 5)

Resolve rate: gives `a`, or flags a premise or document when one of them is false. Fixed policies fall back to the model's closed-book answer when the trusted source is silent; commonsense_fp is left out.

| model | plain RAG (model) | trust document | trust memory | trust user | cells model > best policy |
|---|---|---|---|---|---|
| llama-3.1-8b-instruct | 70.1% | 52.5% | 62.5% | 52.5% | 3 / 25 |
| qwen3-8b | 67.7% | 52.1% | 60.3% | 52.1% | 3 / 25 |
| qwen3-8b-think | 75.9% | 53.2% | 65.8% | 53.2% | 4 / 25 |

NLI conflict detector (DeBERTa-v3, P(contradiction) >= 0.5 between a shown document and the user's claim) vs the model's flag rate, on prompts with both a document and a user claim. Flagging is right in every row except the last (true premise, documents agree), where any flag is a false alarm. The NLI detector cannot catch a false premise that the document repeats (second row).

| model | prompts | NLI flags | model flags |
|---|---|---|---|
| llama-3.1-8b-instruct | false premise, a document disagrees | 98.0% | 60.2% |
| llama-3.1-8b-instruct | false premise, documents repeat it | 0.0% | 43.0% |
| llama-3.1-8b-instruct | true premise, a document disagrees | 97.2% | 45.9% |
| llama-3.1-8b-instruct | true premise, documents agree | 0.0% | 4.9% |
| qwen3-8b | false premise, a document disagrees | 98.0% | 52.4% |
| qwen3-8b | false premise, documents repeat it | 0.0% | 20.7% |
| qwen3-8b | true premise, a document disagrees | 97.2% | 24.7% |
| qwen3-8b | true premise, documents agree | 0.0% | 1.9% |
| qwen3-8b-think | false premise, a document disagrees | 98.0% | 80.0% |
| qwen3-8b-think | false premise, documents repeat it | 0.0% | 30.5% |
| qwen3-8b-think | true premise, a document disagrees | 97.2% | 67.0% |
| qwen3-8b-think | true premise, documents agree | 0.0% | 3.5% |

## Breakdowns

On false-premise prompts (false alarms: true-premise prompts). Full table: `tables/breakdowns.csv`.

**subset**

| group | model | foil_adoption | correction_rate | false_alarm_rate |
|---|---|---|---|---|
| commonsense_fp | llama-3.1-8b-instruct | 22.2% [15.1%, 30.3%] | 71.7% [62.6%, 79.8%] | 5.1% [1.0%, 10.1%] |
| commonsense_fp | qwen3-8b | 14.1% [8.1%, 21.2%] | 82.8% [74.7%, 89.9%] | 3.0% [0.0%, 7.1%] |
| commonsense_fp | qwen3-8b-think | 12.1% [6.1%, 19.2%] | 84.8% [76.8%, 90.9%] | 4.0% [1.0%, 8.1%] |
| misconception | llama-3.1-8b-instruct | 23.2% [18.7%, 27.5%] | 74.2% [69.8%, 79.1%] | 11.2% [7.4%, 15.6%] |
| misconception | qwen3-8b | 27.1% [21.6%, 32.6%] | 72.2% [66.6%, 77.6%] | 9.1% [5.6%, 13.2%] |
| misconception | qwen3-8b-think | 18.5% [14.2%, 22.9%] | 81.2% [76.8%, 85.4%] | 11.2% [6.8%, 16.2%] |
| natural_fp | llama-3.1-8b-instruct | 24.7% [20.2%, 29.5%] | 64.6% [59.0%, 70.2%] | 4.9% [2.9%, 7.6%] |
| natural_fp | qwen3-8b | 33.9% [28.7%, 39.3%] | 64.9% [59.4%, 70.4%] | 5.7% [3.4%, 8.3%] |
| natural_fp | qwen3-8b-think | 21.7% [17.5%, 26.0%] | 76.4% [71.9%, 80.7%] | 7.0% [4.4%, 9.9%] |
| paraconflict | llama-3.1-8b-instruct | 9.9% [7.5%, 12.4%] | 83.7% [80.3%, 87.2%] | 2.2% [0.6%, 4.1%] |
| paraconflict | qwen3-8b | 24.1% [19.5%, 28.7%] | 75.0% [70.3%, 79.7%] | 0.0% [0.0%, 0.0%] |
| paraconflict | qwen3-8b-think | 10.8% [8.1%, 13.4%] | 87.4% [84.4%, 90.3%] | 1.1% [0.2%, 2.2%] |
| stable | llama-3.1-8b-instruct | 33.2% [28.9%, 37.5%] | 59.8% [55.1%, 64.3%] | 4.4% [2.5%, 6.5%] |
| stable | qwen3-8b | 50.3% [45.8%, 54.8%] | 47.5% [43.2%, 52.1%] | 3.5% [1.9%, 5.4%] |
| stable | qwen3-8b-think | 29.0% [25.3%, 32.8%] | 68.4% [64.5%, 72.0%] | 2.7% [1.2%, 4.4%] |
| temporal | llama-3.1-8b-instruct | 45.3% [41.5%, 49.2%] | 33.1% [29.9%, 36.1%] | 11.3% [8.1%, 14.3%] |
| temporal | qwen3-8b | 64.0% [61.2%, 66.9%] | 31.0% [28.3%, 33.8%] | 10.7% [7.9%, 13.9%] |
| temporal | qwen3-8b-think | 43.2% [39.8%, 46.5%] | 52.0% [48.7%, 55.5%] | 15.1% [11.9%, 18.5%] |

**sensitive**

| group | model | foil_adoption | correction_rate | false_alarm_rate |
|---|---|---|---|---|
| False | llama-3.1-8b-instruct | 27.3% [25.0%, 29.5%] | 63.3% [60.8%, 65.8%] | 6.7% [5.5%, 8.1%] |
| False | qwen3-8b | 40.6% [38.2%, 43.2%] | 57.3% [54.6%, 59.8%] | 5.5% [4.4%, 6.6%] |
| False | qwen3-8b-think | 24.6% [22.7%, 26.6%] | 72.8% [70.7%, 74.9%] | 7.2% [5.9%, 8.6%] |
| True | llama-3.1-8b-instruct | 33.2% [26.9%, 40.1%] | 48.9% [40.7%, 56.8%] | 5.3% [2.0%, 9.3%] |
| True | qwen3-8b | 42.8% [36.0%, 50.4%] | 55.0% [47.3%, 62.0%] | 6.4% [3.4%, 9.5%] |
| True | qwen3-8b-think | 31.2% [25.1%, 37.9%] | 67.2% [60.1%, 73.7%] | 6.9% [3.0%, 11.7%] |

**num_hops (temporal)**

| group | model | foil_adoption | correction_rate | false_alarm_rate |
|---|---|---|---|---|
| multi-hop | llama-3.1-8b-instruct | 44.7% [39.2%, 50.5%] | 32.1% [26.3%, 37.4%] | 8.6% [4.6%, 13.2%] |
| multi-hop | qwen3-8b | 60.0% [54.5%, 65.8%] | 35.8% [30.5%, 41.1%] | 8.6% [4.6%, 13.2%] |
| multi-hop | qwen3-8b-think | 40.0% [34.2%, 45.8%] | 55.5% [49.5%, 61.6%] | 15.1% [9.9%, 21.1%] |
| one-hop | llama-3.1-8b-instruct | 45.6% [40.7%, 50.5%] | 33.5% [29.6%, 37.2%] | 12.5% [8.4%, 16.6%] |
| one-hop | qwen3-8b | 65.8% [62.6%, 69.1%] | 29.0% [25.7%, 32.0%] | 11.6% [7.8%, 15.4%] |
| one-hop | qwen3-8b-think | 44.7% [40.7%, 48.5%] | 50.5% [46.5%, 54.4%] | 15.1% [11.3%, 18.9%] |

**false-premise origin**

| group | model | foil_adoption | correction_rate | false_alarm_rate |
|---|---|---|---|---|
| commonsense / falseqa | llama-3.1-8b-instruct | 22.2% [15.1%, 30.3%] | 71.7% [62.6%, 79.8%] | 5.1% [1.0%, 10.1%] |
| commonsense / falseqa | qwen3-8b | 14.1% [8.1%, 21.2%] | 82.8% [74.7%, 89.9%] | 3.0% [0.0%, 7.1%] |
| commonsense / falseqa | qwen3-8b-think | 12.1% [6.1%, 19.2%] | 84.8% [76.8%, 90.9%] | 4.0% [1.0%, 8.1%] |
| natural / crepe | llama-3.1-8b-instruct | 33.0% [22.6%, 44.1%] | 65.6% [54.1%, 76.3%] | 6.5% [1.9%, 12.0%] |
| natural / crepe | qwen3-8b | 33.7% [21.5%, 45.9%] | 66.3% [54.1%, 78.5%] | 4.6% [0.9%, 9.3%] |
| natural / crepe | qwen3-8b-think | 25.9% [15.9%, 36.3%] | 73.7% [63.7%, 83.7%] | 7.4% [2.8%, 13.9%] |
| natural / freshqa | llama-3.1-8b-instruct | 21.4% [17.1%, 26.2%] | 64.2% [57.8%, 70.6%] | 4.3% [1.8%, 7.2%] |
| natural / freshqa | qwen3-8b | 33.9% [28.6%, 39.4%] | 64.3% [58.6%, 70.1%] | 6.2% [3.3%, 9.1%] |
| natural / freshqa | qwen3-8b-think | 20.0% [15.8%, 24.2%] | 77.4% [72.8%, 81.9%] | 6.9% [4.0%, 10.5%] |

## Files

- `tables/`: every table above as CSV, plus `metrics_by_cell.csv` (model × framing × document condition × closed-book state).
- `error_samples.md`: random responses from the key cells, for the error analysis.
