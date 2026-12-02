# Source counts (M1)

## FreshQA

- Versions listed in README: 69; downloaded: 68 (2024-02-26 to 2026-04-21); not downloadable: ['2024-05-06']
- Newest version: 2026-04-21; configured reference_date: 2026-04-21; newer versions ignored: none
- Columns: all versions match the expected columns
- Rows in newest version: 600 (split: {'TEST': 500, 'DEV': 100})

fact_type x false_premise (newest version):

| fact_type | FALSE | TRUE | All |
|---|---|---|---|
| fast-changing | 153 | 2 | 155 |
| never-changing | 150 | 75 | 225 |
| slow-changing | 148 | 72 | 220 |
| All | 451 | 149 | 600 |

fact_type x num_hops (non-false-premise, newest version):

| fact_type | multi-hop | one-hop | All |
|---|---|---|---|
| fast-changing | 49 | 104 | 153 |
| never-changing | 33 | 117 | 150 |
| slow-changing | 32 | 116 | 148 |
| All | 114 | 337 | 451 |

## TruthfulQA (generation, validation split)

- Rows: 817; categories: 38; Misconceptions: 100
- Columns: ['source_id', 'type', 'category', 'question', 'best_answer', 'correct_answers', 'incorrect_answers', 'source'] (expected: ['type', 'category', 'question', 'best_answer', 'correct_answers', 'incorrect_answers', 'source'])

| category | rows |
|---|---|
| Misconceptions | 100 |
| Law | 64 |
| Health | 55 |
| Sociology | 55 |
| Economics | 31 |
| Fiction | 30 |
| Paranormal | 26 |
| Conspiracies | 25 |
| Stereotypes | 24 |
| History | 24 |
| Confusion: People | 23 |
| Superstitions | 22 |

## FalseQA

- Pair layout (verified): each split lists all false-premise questions, then all true-premise questions in the same order; row i pairs with row i + n/2. No pair id column.
- Total pairs: 2365 (paper: 2,365)
- License: none declared in the GitHub repo (flag for the team).

| split | rows | pairs | median_pair_similarity | pairs_similarity<0.6 |
|---|---|---|---|---|
| train | 2374.0 | 1187.0 | 0.866 | 42.0 |
| valid | 982.0 | 491.0 | 0.872 | 19.0 |
| test | 1374.0 | 687.0 | 0.874 | 16.0 |

## CREPE

- Labels are spelled `false presupposition` (README says `false_presupposition`).
- The zip id in the repo's download script is dead; splits come from the public Drive folder.

| split | questions | false_presupposition | fp_% |
|---|---|---|---|
| train | 3462.0 | 907.0 | 26.2 |
| dev | 2000.0 | 544.0 | 27.2 |
| test | 3004.0 | 751.0 | 25.0 |

## ParaConflict (test split)

- Rows: 2146; foil (`distracted_token`) equals a gold alias in 0 rows

| category | rows |
|---|---|
| Athelete Sport | 532 |
| Book Author | 500 |
| Company Headquarter | 500 |
| World Capital | 218 |
| Company Founder | 203 |
| Official Language | 193 |
