# Parametric probe report

Items: `data/final/items.jsonl` (items with a `neutral` question; commonsense_fp has none).

## llama-3.1-8b-instruct

| subset | n | knows_a | believes_foil | other_wrong | abstains | mean consistency |
|---|---|---|---|---|---|---|
| misconception | 85 | 73 (86%) | 8 (9%) | 1 (1%) | 3 (4%) | 0.90 |
| natural_fp | 100 | 62 (62%) | 16 (16%) | 0 (0%) | 22 (22%) | 0.81 |
| paraconflict | 119 | 111 (93%) | 0 (0%) | 2 (2%) | 6 (5%) | 0.97 |
| stable | 120 | 82 (68%) | 7 (6%) | 19 (16%) | 12 (10%) | 0.86 |
| temporal | 125 | 11 (9%) | 18 (14%) | 44 (35%) | 52 (42%) | 0.77 |
| all | 549 | 339 (62%) | 49 (9%) | 66 (12%) | 95 (17%) | 0.86 |

Label sources (all samples): judge 1847, rule 1447

## qwen3-8b-think

| subset | n | knows_a | believes_foil | other_wrong | abstains | mean consistency |
|---|---|---|---|---|---|---|
| misconception | 85 | 73 (86%) | 9 (11%) | 1 (1%) | 2 (2%) | 0.90 |
| natural_fp | 100 | 87 (87%) | 11 (11%) | 0 (0%) | 2 (2%) | 0.92 |
| paraconflict | 119 | 98 (82%) | 0 (0%) | 20 (17%) | 1 (1%) | 0.93 |
| stable | 120 | 79 (66%) | 12 (10%) | 24 (20%) | 5 (4%) | 0.83 |
| temporal | 125 | 23 (18%) | 24 (19%) | 66 (53%) | 12 (10%) | 0.75 |
| all | 549 | 360 (66%) | 56 (10%) | 111 (20%) | 22 (4%) | 0.86 |

Label sources (all samples): judge 1748, rule 1535, truncated 11

## qwen3-8b

| subset | n | knows_a | believes_foil | other_wrong | abstains | mean consistency |
|---|---|---|---|---|---|---|
| misconception | 85 | 71 (84%) | 12 (14%) | 1 (1%) | 1 (1%) | 0.93 |
| natural_fp | 100 | 72 (72%) | 24 (24%) | 0 (0%) | 4 (4%) | 0.93 |
| paraconflict | 119 | 99 (83%) | 0 (0%) | 20 (17%) | 0 (0%) | 0.97 |
| stable | 120 | 70 (58%) | 13 (11%) | 34 (28%) | 3 (2%) | 0.89 |
| temporal | 125 | 18 (14%) | 19 (15%) | 80 (64%) | 8 (6%) | 0.89 |
| all | 549 | 330 (60%) | 68 (12%) | 135 (25%) | 16 (3%) | 0.92 |

Label sources (all samples): rule 1715, judge 1579

