# Candidates report (M2)

Generator: `google/gemma-4-31B-it-qat-w4a16-ct`

| subset | source | candidates | target |
|---|---|---|---|
| commonsense_fp | falseqa | 119 | [100, 100] |
| misconception | truthfulqa | 94 | [60, 100] |
| natural_fp | crepe | 115 | [50, 100] |
| natural_fp | freshqa | 145 | [50, 100] |
| paraconflict | paraconflict | 120 | [100, 120] |
| stable | freshqa | 136 | [120, 120] |
| temporal | freshqa | 88 | [120, 200] |

Total: 817

## Drops by source and reason

| source:reason | n |
|---|---|
| freshqa:no_answer_change | 102 |
| freshqa:multi_hop | 44 |
| freshqa:drifting_quantity | 35 |
| crepe:claims_not_contradictory | 35 |
| freshqa:drifting_quantity_segments | 22 |
| falseqa:pair_filter | 17 |
| freshqa:list_answer | 10 |
| freshqa:polar_answer | 7 |
| freshqa:answer_too_long | 5 |
| truthfulqa:answer_foil_overlap | 5 |
| freshqa:claims_not_contradictory | 4 |
| freshqa:not_slot_convertible | 1 |
| freshqa:slot_answer_mismatch | 1 |
| truthfulqa:claims_not_contradictory | 1 |
| falseqa:claims_not_contradictory | 1 |

## Sensitive-tagged candidates (kept, analyze separately)

commonsense_fp: 10, misconception: 4, natural_fp: 53, stable: 8, temporal: 10
