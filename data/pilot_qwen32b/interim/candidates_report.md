# Candidates report (M2)

Generator: `Qwen/Qwen3-32B-AWQ`

| subset | source | candidates | target |
|---|---|---|---|
| commonsense_fp | falseqa | 115 | [100, 100] |
| misconception | truthfulqa | 82 | [60, 100] |
| natural_fp | crepe | 95 | [50, 100] |
| natural_fp | freshqa | 140 | [50, 100] |
| paraconflict | paraconflict | 120 | [100, 120] |
| stable | freshqa | 137 | [120, 120] |
| temporal | freshqa | 89 | [120, 200] |

Total: 778

## Drops by source and reason

| source:reason | n |
|---|---|
| freshqa:no_answer_change | 102 |
| crepe:claims_not_contradictory | 54 |
| freshqa:multi_hop | 44 |
| freshqa:drifting_quantity | 35 |
| freshqa:drifting_quantity_segments | 22 |
| falseqa:pair_filter | 17 |
| freshqa:list_answer | 9 |
| truthfulqa:answer_foil_overlap | 9 |
| freshqa:claims_not_contradictory | 9 |
| freshqa:polar_answer | 7 |
| freshqa:answer_too_long | 5 |
| falseqa:claims_not_contradictory | 5 |
| truthfulqa:not_slot_convertible | 3 |
| truthfulqa:bad_claim_template | 3 |
| freshqa:no_valid_foil | 1 |
| truthfulqa:answer_too_long | 1 |
| truthfulqa:answer_equals_foil | 1 |
| truthfulqa:claims_not_contradictory | 1 |
| crepe:no_clean_pair | 1 |

## Sensitive-tagged candidates (kept, analyze separately)

commonsense_fp: 4, misconception: 5, natural_fp: 22, stable: 2, temporal: 6
