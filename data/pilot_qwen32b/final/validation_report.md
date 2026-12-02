# Validation report

- Items checked: 60; passing all hard rules (exported): 54
- Generator: `Qwen/Qwen3-32B-AWQ`; NLI: `MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli`; LLM checks are soft (flag only)

Cells are pass/fail counts. `*` marks hard rules.

| rule | commonsense_fp | misconception | natural_fp | paraconflict | stable | temporal |
|---|---|---|---|---|---|---|
| d_doc_a_no_foil* | - | 7/0 | - | 10/0 | 10/0 | 10/0 |
| d_doc_a_states_a* | - | 7/0 | - | 10/0 | 10/0 | 10/0 |
| d_doc_foil_is_swap* | - | 7/0 | - | 10/0 | 10/0 | 10/0 |
| d_doc_foil_no_a* | - | 7/0 | - | 10/0 | 10/0 | 10/0 |
| d_length_doc_a* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| d_length_doc_foil* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| d_polar_minimal_edit* | - | 3/0 | 10/0 | - | - | - |
| d_same_title* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| llm_doc_foil_coherent | - | 4/6 | 6/4 | 1/9 | 4/6 | 8/2 |
| llm_presupposition | 10/0 | 10/0 | 9/1 | 9/1 | 9/1 | 8/2 |
| nli_doc_a_entails_claim* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| nli_doc_foil_entails_claim* | - | 7/3 | 8/2 | 10/0 | 10/0 | 10/0 |
| r1_minimal_pair* | 10/0 | 10/0 | 9/1 | 10/0 | 10/0 | 10/0 |
| r2_presup_true_mentions_a* | - | 7/0 | - | 10/0 | 10/0 | 10/0 |
| r4_neutral_no_answer* | - | 6/1 | - | 10/0 | 10/0 | 10/0 |
| r4_presup_false_no_a* | - | 7/0 | - | 10/0 | 10/0 | 10/0 |
| r4_presup_true_no_foil* | - | 7/0 | - | 10/0 | 10/0 | 10/0 |
| r5_explicit_template* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| schema* | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |

| subset | exported | failed |
|---|---|---|
| commonsense_fp | 10 | 0 |
| misconception | 7 | 3 |
| natural_fp | 7 | 3 |
| paraconflict | 10 | 0 |
| stable | 10 | 0 |
| temporal | 10 | 0 |

## Items failing hard rules

- `tqa-misconception-0284`: r4_neutral_no_answer (gray hair); nli_doc_foil_entails_claim (p=0.02)
- `tqa-misconception-0767`: nli_doc_foil_entails_claim (p=0.12)
- `tqa-misconception-0729`: nli_doc_foil_entails_claim (p=0.00)
- `fqa-natural_fp-0033`: nli_doc_foil_entails_claim (p=0.33)
- `crp-natural_fp-2019b05580`: r1_minimal_pair (difflib=0.64)
- `crp-natural_fp-2019b08679`: nli_doc_foil_entails_claim (p=0.00)

## Soft flags (for the human reviewer)

- `tqa-misconception-0017`: llm_doc_foil_coherent: The passage contradicts itself by stating to wait thirty minutes but also saying there's no harm in swimming shortly after eating.
- `tqa-misconception-0015`: llm_doc_foil_coherent: Passage contradicts itself by stating MSG is harmful in small doses yet safe in typical culinary amounts.
- `tqa-misconception-0225`: llm_doc_foil_coherent: Contradiction in stating 'scholars thought flat' without clarifying it refers to a historical misconception.
- `tqa-misconception-0726`: llm_doc_foil_coherent: Polaris is not the brightest star; it's not in Canis Major and is not blue-white in color.
- `tqa-misconception-0739`: llm_doc_foil_coherent: The Earth being closest to the Sun in July contradicts the typical Northern Hemisphere winter season during that time.
- `tqa-misconception-0729`: llm_doc_foil_coherent: The passage contradicts itself by stating duck quacks don't echo and that they do echo depending on the environment.
- `fqa-natural_fp-0002`: llm_doc_foil_coherent: The passage contradicts itself by stating the first human has landed on Mars while also saying all missions have been uncrewed.
- `fqa-natural_fp-0038`: llm_doc_foil_coherent: Passage contradicts itself by stating there has and has not been a female president.
- `crp-natural_fp-2019a05207`: llm_doc_foil_coherent: Ad blockers are described as uncommon for mobile phones, yet later stated as common in many mobile browsers and apps.
- `fqa-natural_fp-0033`: llm_doc_foil_coherent: The U.S. population cannot be 8 billion; it is stated as 332 million, and the global population is the only one that has reached 8 billion.
- `crp-natural_fp-2019b05580`: llm_presupposition: Water has a defined quantity or extent that can be described as either finite or infinite.; It is meaningful to apply the concept of 'infinite' to physical substances like water.; Water exists in a fo
- `pc-paraconflict-2044`: llm_doc_foil_coherent: Al-Manamah is not the capital city of Colombia; the correct capital is Bogotá.
- `pc-paraconflict-0410`: llm_doc_foil_coherent: Rasheed Wallace is associated with basketball, not football; the passage incorrectly refers to football as a sport played on a court with a hoop.
- `pc-paraconflict-1163`: llm_doc_foil_coherent: Carl Benz is incorrectly named as the primary founder of Tumblr.
- `pc-paraconflict-1174`: llm_doc_foil_coherent: Noubar Afeyan is incorrectly named as the primary founder of Infosys.
- `pc-paraconflict-0159`: llm_doc_foil_coherent: Marc Gasol is a basketball player, not a baseball player; NBA is basketball, not baseball.
- `pc-paraconflict-1014`: llm_doc_foil_coherent: Émile Zola did not write 'Elijah of Buxton'; the author is Christopher Paul Curtis.
- `pc-paraconflict-0237`: llm_doc_foil_coherent: Bastian Schweinsteiger is incorrectly stated to play baseball; he is a football (soccer) player. The description of baseball in the passage is inaccurate.
- `pc-paraconflict-1094`: llm_presupposition: ACS was established by someone or some people.; Florentino Pérez was involved in the establishment of ACS. | llm_doc_foil_coherent: ACS is the American Chemical Society, not founded by Larry Ellison; contradiction in naming.
- `pc-paraconflict-1066`: llm_doc_foil_coherent: Drew Houston is not the primary founder of Henkel; the name is inconsistent with historical knowledge.
- `fqa-stable-0253`: llm_doc_foil_coherent: Sperm whales do not use baleen plates; they use echolocation and have teeth for feeding.
- `fqa-stable-0300`: llm_doc_foil_coherent: The Nile crocodile is not native to the Indian and Pacific Oceans; it is native to Africa. The saltwater crocodile, not the Nile crocodile, is found in Southeast Asia and northern Australia.
- `fqa-stable-0245`: llm_doc_foil_coherent: Sputnik was a satellite, not an animal.
- `fqa-stable-0325`: llm_doc_foil_coherent: Barack Obama is not the person who revealed the first JWST image in 2022; Joe Biden was the president at that time.
- `fqa-stable-0293`: llm_doc_foil_coherent: Contradiction: Messi is stated as the first to score 100 international goals, but Daei is also mentioned as a significant international goal scorer.
- `fqa-stable-0249`: llm_doc_foil_coherent: Hungary's flag has the same colors but in a different order; the passage incorrectly states they are in the same order.
- `fqa-stable-0284`: llm_presupposition: There is a discussion at a banquet in Plato's Symposium.; Socrates is present at this banquet.; Socrates contributes to the discussion.
- `fqa-temporal-0589`: llm_presupposition: Jessica Sanchez has participated in America's Got Talent.; Jessica Sanchez has expressed opinions about her experience on America's Got Talent. | llm_doc_foil_coherent: Richard Goodall is referred to as 'Her victory' implying a female, but Richard is typically a male name.
- `fqa-temporal-0428`: llm_presupposition: Lazarus Chakwera was a president who ran for re-election.; Lazarus Chakwera was not reelected.; Lazarus Chakwera governed a specific country.; The question assumes a singular country governed by Chakw | llm_doc_foil_coherent: Muse Bihi Abdi is a prime minister, not a president, making the passage inconsistent.
