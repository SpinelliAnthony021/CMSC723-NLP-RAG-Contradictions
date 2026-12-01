# Candidates report (M2)

Generator: `Qwen/Qwen3-8B-AWQ`

| subset | source | candidates | target |
|---|---|---|---|
| commonsense_fp | falseqa | 117 | [100, 100] |
| misconception | truthfulqa | 61 | [60, 100] |
| natural_fp | crepe | 114 | [50, 100] |
| natural_fp | freshqa | 141 | [50, 100] |
| paraconflict | paraconflict | 120 | [100, 120] |
| stable | freshqa | 103 | [120, 120] |
| temporal | freshqa | 87 | [120, 200] |

Total: 743

## Drops by source and reason

| source:reason | n |
|---|---|
| freshqa:no_answer_change | 102 |
| freshqa:multi_hop | 44 |
| crepe:claims_not_contradictory | 36 |
| freshqa:drifting_quantity | 35 |
| freshqa:no_valid_foil | 33 |
| truthfulqa:bad_claim_template | 28 |
| freshqa:drifting_quantity_segments | 23 |
| falseqa:pair_filter | 17 |
| freshqa:list_answer | 9 |
| freshqa:claims_not_contradictory | 8 |
| freshqa:polar_answer | 7 |
| truthfulqa:answer_foil_overlap | 7 |
| freshqa:answer_too_long | 5 |
| truthfulqa:answer_too_long | 4 |
| freshqa:bad_claim_template | 3 |
| falseqa:claims_not_contradictory | 3 |

## Sensitive-tagged candidates (kept, analyze separately)

misconception: 1, natural_fp: 6, stable: 7, temporal: 8
