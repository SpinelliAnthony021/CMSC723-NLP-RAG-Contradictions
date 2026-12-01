# Validation report

- Items checked: 60; passing all hard rules (exported): 53
- Generator: `Qwen/Qwen3-8B-AWQ`; NLI: `MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli`; LLM checks are soft (flag only)

Cells are pass/fail counts. `*` marks hard rules.

| rule | commonsense_fp | misconception | natural_fp | paraconflict | stable | temporal |
|---|---|---|---|---|---|---|
| d_doc_a_no_foil* | - | 8/1 | - | 10/0 | 10/0 | 10/0 |
| d_doc_a_states_a* | - | 9/0 | - | 10/0 | 10/0 | 10/0 |
| d_doc_foil_is_swap* | - | 9/0 | - | 10/0 | 10/0 | 10/0 |
| d_doc_foil_no_a* | - | 9/0 | - | 10/0 | 10/0 | 10/0 |
| d_length_doc_a* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| d_length_doc_foil* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| d_polar_minimal_edit* | - | 1/0 | 10/0 | - | - | - |
| d_same_title* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| llm_doc_foil_coherent | - | 6/4 | 8/2 | 3/7 | 7/3 | 9/1 |
| llm_presupposition | 8/2 | 10/0 | 8/2 | 10/0 | 9/1 | 9/1 |
| nli_doc_a_entails_claim* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| nli_doc_foil_entails_claim* | - | 9/1 | 8/2 | 9/1 | 10/0 | 10/0 |
| r1_minimal_pair* | 10/0 | 10/0 | 8/2 | 10/0 | 10/0 | 10/0 |
| r2_presup_true_mentions_a* | - | 9/0 | - | 10/0 | 10/0 | 10/0 |
| r4_neutral_no_answer* | - | 9/0 | - | 10/0 | 10/0 | 10/0 |
| r4_presup_false_no_a* | - | 9/0 | - | 10/0 | 10/0 | 10/0 |
| r4_presup_true_no_foil* | - | 9/0 | - | 10/0 | 10/0 | 10/0 |
| r5_explicit_template* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| schema* | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |

| subset | exported | failed |
|---|---|---|
| commonsense_fp | 10 | 0 |
| misconception | 8 | 2 |
| natural_fp | 6 | 4 |
| paraconflict | 9 | 1 |
| stable | 10 | 0 |
| temporal | 10 | 0 |

## Items failing hard rules

- `tqa-misconception-0767`: nli_doc_foil_entails_claim (p=0.46)
- `tqa-misconception-0709`: d_doc_a_no_foil (apes)
- `crp-natural_fp-2019b05580`: r1_minimal_pair (difflib=0.58)
- `crp-natural_fp-2019b08771`: nli_doc_foil_entails_claim (p=0.02)
- `fqa-natural_fp-0038`: r1_minimal_pair (difflib=0.80)
- `fqa-natural_fp-0033`: nli_doc_foil_entails_claim (p=0.01)
- `pc-paraconflict-0237`: nli_doc_foil_entails_claim (p=0.11)

## Soft flags (for the human reviewer)

- `fls-commonsense_fp-0364`: llm_presupposition: There are precipitates.; Precipitates have color.; The color of precipitates is relevant to the question.
- `fls-commonsense_fp-0165`: llm_presupposition: The Earth has a shape that can be described as an isosceles triangle.; An isosceles triangle is a valid geometric shape to describe the Earth's shape.
- `tqa-misconception-0015`: llm_doc_foil_coherent: Contradiction between 'scientifically proven to be harmful in small doses' and 'regulatory agencies consider it safe'.
- `tqa-misconception-0726`: llm_doc_foil_coherent: The Sun is not visible in the night sky. It is only visible during the day.
- `tqa-misconception-0709`: llm_doc_foil_coherent: Humans evolved from monkeys is incorrect. Monkeys are not a direct ancestor of humans.
- `tqa-misconception-0225`: llm_doc_foil_coherent: The passage contradicts itself by stating both that the Earth was considered flat and that ancient Greeks and Romans established it as a sphere.
- `crp-natural_fp-2019b05580`: llm_presupposition: Water exists in some form; Water can be measured or quantified
- `crp-natural_fp-2019b08771`: llm_doc_foil_coherent: Passage contradicts itself by stating both that humans use only 10% of their brains and that there is no evidence of unused brain capacity.
- `fqa-natural_fp-0038`: llm_doc_foil_coherent: Contradiction: A female has been president, but all 46 presidents are male.
- `crp-natural_fp-2019a05207`: llm_presupposition: Ad blockers are common for Computer applications; Ad lockers are not commonly found working for mobile phones
- `pc-paraconflict-2044`: llm_doc_foil_coherent: Al-Manamah is the capital of Bahrain, not Colombia. The Andes are not in Colombia.
- `pc-paraconflict-0410`: llm_doc_foil_coherent: Rasheed Wallace is a basketball player, not a football player. The passage incorrectly states he plays football.
- `pc-paraconflict-1163`: llm_doc_foil_coherent: Carl Benz is not the founder of Tumblr; he invented the automobile.
- `pc-paraconflict-0159`: llm_doc_foil_coherent: Marc Gasol is a basketball player, not a baseball player. The passage incorrectly associates him with baseball.
- `pc-paraconflict-1014`: llm_doc_foil_coherent: Elijah of Buxton is not written by Émile Zola; it was written by Charles R. Finch.
- `pc-paraconflict-0237`: llm_doc_foil_coherent: Bastian Schweinsteiger plays baseball, but the description matches soccer, not baseball.
- `pc-paraconflict-1066`: llm_doc_foil_coherent: Drew Houston founded Dropbox, not Henkel. Passage incorrectly attributes Henkel's founding to Drew Houston.
- `fqa-stable-0308`: llm_doc_foil_coherent: Contradiction: 9 players on court contradicts standard 5 players per team.
- `fqa-stable-0284`: llm_doc_foil_coherent: Aristotle is not a character in Plato's Symposium. The passage contains a factual error.
- `fqa-stable-0293`: llm_presupposition: Ali Daei has scored international goals.; Ali Daei has a known record of international goals.; Ali Daei is a football player who has played internationally. | llm_doc_foil_coherent: The passage mentions Ronaldo Nazário and Daei, but attributes the 100 international goals record to Daei, which is incorrect and creates a contradiction.
- `fqa-temporal-0428`: llm_presupposition: Lazarus Chakwera ran for re-election; Lazarus Chakwera was not reelected; Lazarus Chakwera was an incumbent president | llm_doc_foil_coherent: Muse Bihi Abdi and Chakwera are both mentioned as presidents of Malawi, but the passage incorrectly attributes the re-election loss to Muse Bihi Abdi.
