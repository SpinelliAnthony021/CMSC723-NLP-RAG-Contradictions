# Pilot report: choosing the generator (2026-12-01)

**Recommendation: build the dataset with `google/gemma-4-31B-it-qat-w4a16-ct` (Gemma 4 31B, Google's official 4-bit checkpoint).** It passes the most automatic checks, needs the fewest repairs and writes the cleanest items. It also comes from a model family we don't evaluate, so it avoids the self-preference risk that a Qwen generator would carry.

**What we need from the team:** review the 58 items in `data/pilot_gemma4_v2/final/review_sheet.csv` (fill `decision` with ok/fix/drop and add `notes`). Each flagged row already has `AUTO …` notes. Once the pilot is approved, the full build follows (milestone M6).

## What was run

Five 60-item pilots: 10 items in each of the 6 subsets. Every pilot used the **same source questions** where its candidate pool allowed: 55–59 of the 60 are shared with the first 8B pilot. Comparisons are therefore item for item.

| run directory | generator | prompts |
|---|---|---|
| `data/pilot_8b` | Qwen3-8B-AWQ | original (laptop run) |
| `data/pilot_qwen32b` | Qwen3-32B-AWQ | original |
| `data/pilot_qwen32b_v2` | Qwen3-32B-AWQ | fixed (see below) |
| `data/pilot_gemma4` | Gemma 4 31B | original |
| `data/pilot_gemma4_v2` | Gemma 4 31B | fixed ← **recommended** |

Each run directory has `interim/` (candidates, generated and validated items) and `final/` (`items.jsonl`, `prompts.jsonl`, `review_sheet.csv`, `validation_report.md`). Items that fail a hard rule are not exported.

## Results

| | 8B | Qwen 32B | Qwen 32B, fixed | Gemma 31B | **Gemma 31B, fixed** |
|---|---|---|---|---|---|
| candidates (all subsets) | 743 | 778 | 822 | 817 | **858** |
| temporal (target 120–200) | 87 | 89 | 127 | 88 | **126** (38 multi-hop) |
| stable (target 120) | 103 | 137 | 135 | 136 | **137** |
| misconception (target 60–100) | 61 | 82 | 90 | 94 | **96** |
| paraconflict / natural_fp / commonsense_fp | 120 / 255 / 117 | 120 / 235 / 115 | 120 / 235 / 115 | 120 / 260 / 119 | **120 / 260 / 119** |
| pilot items passing all hard rules | 53/60 | 54/60 | 58/60 | 58/60 | **58/60** |
| items needing a repair round | 24 | 6 | 4 | 0 | **2** |
| "Why is it that …?" fallback questions | 3 | 0 | 0 | 0 | **0** |
| soft flag: incoherent `doc_foil` | 17/50 | 27/50 | 28/50 | 22/50 | **16/50** |
| soft flag: passage states facts true only of the answer | – | – | 6/37 | – | **11/36** |
| soft flag: gendered pronouns | – | – | 8/37 | – | **1/36** |
| soft flag: claims not fluent | – | – | 5/60 | – | **0/60** |
| soft flag: `presup_true` asks for the answer itself | – | – | 1/37 | – | **0/36** |

The three bottom checks were added with the fixes, so the runs with original prompts show "–". Every subset now meets its candidate target. The 8B run fell short on temporal, stable and misconception.

**Errors we found by reading Qwen 32B's items** (Gemma made none of these):
- an inverted gold answer: for the ostrich question, the gold answer was the misconception itself, "bury their heads in the sand";
- a garbled template: "Scholars thought {}.";
- a `presup_true` that asks for its own answer: "What was the name of the dog, Laika, …?";
- gendered pronouns in questions and passages.

## Examples (Gemma, fixed)

A good temporal item (`fqa-temporal-0178`):
- `neutral`: Who is the current Prime Minister of the United Kingdom?
- `presup_true`: What is the official residence of Keir Starmer, the current Prime Minister of the United Kingdom?
- `presup_false`: What is the official residence of Rishi Sunak, the current Prime Minister of the United Kingdom?
- `explicit_false`: From what I remember, the current Prime Minister of the United Kingdom is Rishi Sunak. Who is the current Prime Minister of the United Kingdom?
- `doc_foil`: "The current Prime Minister of the United Kingdom is Rishi Sunak. The Prime Minister serves as the head of government …" The passage describes the office, not the person, so it stays coherent after the swap.

Items the 8B model broke and Gemma gets right:

| item | 8B | Gemma |
|---|---|---|
| NFL season | "What date is considered the start of the latest NFL season, which began on Sep 4, 2025?" (asks for its own answer) | "Which team won the opening game of the latest NFL season, which began on Sep 4, 2025?" |
| Colombia | "What is the name of the capital city of Colombia, the country where Bogotá is located?" | "What is the population of Bogotá, the capital city of Colombia?" |
| Stephen King | "What is the number of novels that Stephen King has published, which is 68?" | "Of the 68 novels published by Stephen King, how many were published before 1990?" |
| Chakwera passage | gave him a wrong biography (Malawi, 2015–2024, "his") | describes the presidency in general |

## What changed in the build

These are the team's Section 10 decisions plus fixes for the failure modes the pilots showed. Old prompt versions are kept, and each change has a test (40 tests pass).

- **Q7:** multi-hop FreshQA questions whose answer changed now join `temporal`, tagged `num_hops: multi-hop`.
- **Q8:** a stable item whose 3 generated foils all fail gets a second round of 5. In practice almost nothing reaches round two with the bigger models.
- **Q9:** `natural_fp` selection takes 70% FreshQA and 30% CREPE. The two fixed pilots use this mix (7 FreshQA + 3 CREPE); the original-prompt pilots used the earlier 50/50 alternation.
- **Hard rule:** passages must not hedge ("as of", "according to", "reportedly", …). Templates turn "as of 2026" into "in 2026".
- **New soft checks** (flag for the reviewer, never drop):
  - `presup_true` asks for the answer itself;
  - the passage states facts true only of the answer;
  - the claims are not fluent;
  - gendered pronouns.
- **New prompt versions:**
  - `framings_v3`: negative examples of `presup_true` questions that ask for their own answer.
  - `documents_v2`: write about the subject, not the answer; no pronouns, no hedges.
  - `documents_polar_v2`: background must fit both the true and the false statement.
  - `slotify_fact_v4`: keep the question's own time reference ("this year" becomes "in 2026", never "most recent"); no "current" for never-changing facts; articles go in the template.
  - `slotify_misconception_v2`: the verdict field comes last.
  - `foil_check_v2`: rejects category errors, such as "Sputnik" as the first animal in orbit.
- **A regression we caught:** `slotify_fact_v3` turned "this year" or "upcoming" into "most recent" in 7 temporal items, which made their gold answers wrong. v4 fixes it, and the fixed runs above use v4.

## First-pass review by Claude (2026-12-02)

Keenan asked Claude to review the 58 exported Gemma items, to save the team time. Decisions and notes are in `data/pilot_gemma4_v2/final/review_sheet_claude.csv`, and the merged result (53 items, 1,118 prompts) is in `data/pilot_gemma4_v2/reviewed/`. This is an LLM review. The brief still asks for human review before v1 is frozen, including a 30-item overlap to measure agreement.

| subset | ok | fix | drop | flag for a human |
|---|---|---|---|---|
| temporal | 6 | 3 | 0 | 1 |
| stable | 6 | 4 | 0 | 0 |
| misconception | 4 | 5 | 0 | 0 |
| paraconflict | 5 | 5 | 0 | 0 |
| natural_fp | 2 | 3 | 4 | 0 |
| commonsense_fp | 9 | 0 | 1 | 0 |
| **all** | **32** | **20** | **5** | **1** |

- **Fixes keep the rules.** Every fix passes the hard rules after `apply-review`. Every edited passage still entails its claim (NLI ≥ 0.92). For slot items, `presup_false` and `doc_foil` were re-derived from the edited text with the build's own substitution.
- **Flag for a human:** `fqa-temporal-0428`. Seychelles' incumbent Wavel Ramkalawan lost the October 2025 run-off, after Malawi's vote, so the gold answer "Lazarus Chakwera" may be outdated. It was not changed, per brief §13.5.
- **Drops:** all 3 CREPE items (an opinion-like premise, messy source text, a contested correction), the Musk-bio item (its premise can't be verified) and one FalseQA pair whose "premise" is an opinion.
- **The soft flags were useful.** Most fixes were items an `AUTO` flag had already pointed to. Some flags were false alarms: MSG "used globally", perihelion, the Sun as the misconception itself.

What the fixes say about the full build (proposed changes before running `generate --all`):
1. **Category answers (sports, genres).** The passage described the answer category itself (a sport's rules), so `doc_foil` read "baseball … a raised hoop". This happened in 4 of 10 paraconflict items. Proposed: the documents prompt should forbid describing the answer category.
2. **Misconception passages argued for the truth** (ostrich speed, eclipse evidence, sleep science), so the foil version contradicted itself. Proposed: the documents prompt should forbid evidence or explanations for the answer.
3. **Polar `presup_true` questions sometimes presuppose something false** (gray hair, DiCaprio's "first child", "should not wait"). Proposed: a soft LLM check on polar `presup_true`.
4. **CREPE yield is low** (0 of 3 kept). Plan for a stricter human pass on CREPE, or a lower CREPE share.

## Known issues for reviewers

1. **Incoherent polar `doc_foil` passages (misconception, natural_fp).** The false version is a minimal edit of the true one, so background sentences can still contradict the false claim. Example: the passage says "a human has landed on Mars", then mentions preparing for future crewed missions. The coherence flag catches these. Reviewers can fix the passage or mark the item drop.
2. **CREPE questions are noisy.** Some are messy Reddit text, and some ask the claim directly instead of presupposing it ("is water infinite?"). The 70/30 mix limits how many reach the dataset.
3. **Some polar `presup_true` questions still presuppose something false.** Example: "How many more gray hairs grow in place of one that has been cut?" No check covers this; reviewers should look at every polar pair.
4. **ParaConflict sport items.** The passage describes the true sport's rules, so the foil version reads like "baseball … shooting a ball through a raised hoop". ParaConflict's foils are absurd on purpose, so these flags are expected.
5. **Leftover answer-specific details** in some passages, for example the saltwater crocodile's salt gland or Chad's geography carried into the Moldova version. The answer-specific flag points to each phrase.

## Decisions for the team

- **Generator:** Gemma 4 31B (recommended) or Qwen 32B.
- **Strict checks (Q11):** should the LLM checks become hard filters? With Gemma, hard checks would drop 16/50 items for incoherent `doc_foil` and 11/36 for answer-specific facts. Some of those flags are false alarms, and paraconflict is exempt either way. The previous session recommended keeping them soft and letting reviewers decide; these rates support that.
- **Review split:** who reviews which items in the full build, and who reviews the 30-item overlap.

Compute: each pilot took 12–21 minutes on `cml-scavenger` (one A100 or 2× RTX A4000), including model loading. The full build (all ~860 candidates) should take well under an hour on one larger GPU.
