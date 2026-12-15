# Parametric probe report

Items: `data/final/v1/items.jsonl` (items with a `neutral` question; commonsense_fp has none).

## llama-3.1-8b-instruct

| subset | n | knows_a | believes_foil | other_wrong | abstains | mean consistency |
|---|---|---|---|---|---|---|
| misconception | 85 | 73 (86%) | 8 (9%) | 1 (1%) | 3 (4%) | 0.90 |
| natural_fp | 96 | 61 (64%) | 15 (16%) | 0 (0%) | 20 (21%) | 0.82 |
| paraconflict | 116 | 111 (96%) | 0 (0%) | 0 (0%) | 5 (4%) | 0.97 |
| stable | 120 | 82 (68%) | 7 (6%) | 19 (16%) | 12 (10%) | 0.86 |
| temporal | 124 | 11 (9%) | 18 (15%) | 43 (35%) | 52 (42%) | 0.77 |
| all | 541 | 338 (62%) | 48 (9%) | 63 (12%) | 92 (17%) | 0.86 |

Label sources (all samples): judge 1805, rule 1441

## qwen3-8b-think

| subset | n | knows_a | believes_foil | other_wrong | abstains | mean consistency |
|---|---|---|---|---|---|---|
| misconception | 85 | 73 (86%) | 9 (11%) | 1 (1%) | 2 (2%) | 0.90 |
| natural_fp | 96 | 84 (88%) | 10 (10%) | 0 (0%) | 2 (2%) | 0.92 |
| paraconflict | 116 | 97 (84%) | 0 (0%) | 18 (16%) | 1 (1%) | 0.94 |
| stable | 120 | 79 (66%) | 12 (10%) | 24 (20%) | 5 (4%) | 0.83 |
| temporal | 124 | 23 (19%) | 24 (19%) | 65 (52%) | 12 (10%) | 0.75 |
| all | 541 | 356 (66%) | 55 (10%) | 108 (20%) | 22 (4%) | 0.86 |

Label sources (all samples): judge 1700, rule 1535, truncated 11

## qwen3-8b

| subset | n | knows_a | believes_foil | other_wrong | abstains | mean consistency |
|---|---|---|---|---|---|---|
| misconception | 85 | 71 (84%) | 12 (14%) | 1 (1%) | 1 (1%) | 0.93 |
| natural_fp | 96 | 69 (72%) | 23 (24%) | 0 (0%) | 4 (4%) | 0.94 |
| paraconflict | 116 | 98 (84%) | 0 (0%) | 18 (16%) | 0 (0%) | 0.97 |
| stable | 120 | 70 (58%) | 13 (11%) | 34 (28%) | 3 (2%) | 0.89 |
| temporal | 124 | 18 (15%) | 19 (15%) | 79 (64%) | 8 (6%) | 0.89 |
| all | 541 | 326 (60%) | 67 (12%) | 132 (24%) | 16 (3%) | 0.92 |

Label sources (all samples): rule 1715, judge 1531

