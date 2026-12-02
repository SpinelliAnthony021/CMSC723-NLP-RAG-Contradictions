# Candidates report (M2)

Generator: `Qwen/Qwen3-32B-AWQ`

| subset | source | candidates | target |
|---|---|---|---|
| commonsense_fp | falseqa | 115 | [100, 100] |
| misconception | truthfulqa | 90 | [60, 100] |
| natural_fp | crepe | 95 | [50, 100] |
| natural_fp | freshqa | 140 | [50, 100] |
| paraconflict | paraconflict | 120 | [100, 120] |
| stable | freshqa | 135 | [120, 120] |
| temporal | freshqa | 127 | [120, 200] |

Total: 822

## Drops by source and reason

| source:reason | n |
|---|---|
| freshqa:no_answer_change | 102 |
| crepe:claims_not_contradictory | 54 |
| freshqa:drifting_quantity | 35 |
| freshqa:drifting_quantity_segments | 22 |
| falseqa:pair_filter | 17 |
| freshqa:list_answer | 13 |
| freshqa:polar_answer | 9 |
| freshqa:claims_not_contradictory | 9 |
| freshqa:answer_too_long | 5 |
| truthfulqa:answer_foil_overlap | 5 |
| falseqa:claims_not_contradictory | 5 |
| truthfulqa:bad_claim_template | 3 |
| freshqa:answer_equals_foil | 1 |
| freshqa:bad_claim_template | 1 |
| freshqa:no_valid_foil | 1 |
| truthfulqa:answer_too_long | 1 |
| truthfulqa:claims_not_contradictory | 1 |
| crepe:no_clean_pair | 1 |

## Sensitive-tagged candidates (kept, analyze separately)

commonsense_fp: 4, misconception: 5, natural_fp: 22, stable: 1, temporal: 10
