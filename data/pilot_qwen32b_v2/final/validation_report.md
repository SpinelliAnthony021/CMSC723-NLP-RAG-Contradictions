# Validation report

- Items checked: 60; passing all hard rules (exported): 58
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
| d_no_hedge* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| d_polar_minimal_edit* | - | 3/0 | 10/0 | - | - | - |
| d_same_title* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| gendered_pronouns | - | 7/0 | - | 8/2 | 8/2 | 6/4 |
| llm_claims_fluent | 10/0 | 8/2 | 10/0 | 10/0 | 7/3 | 10/0 |
| llm_doc_a_no_answer_specific | - | 7/0 | - | 7/3 | 8/2 | 9/1 |
| llm_doc_foil_coherent | - | 2/8 | 3/7 | 0/10 | 8/2 | 9/1 |
| llm_presup_true_not_answer | - | 7/0 | - | 10/0 | 10/0 | 9/1 |
| llm_presupposition | 10/0 | 8/2 | 10/0 | 8/2 | 9/1 | 9/1 |
| nli_doc_a_entails_claim* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| nli_doc_foil_entails_claim* | - | 10/0 | 9/1 | 10/0 | 10/0 | 10/0 |
| r1_minimal_pair* | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| r2_presup_true_mentions_a* | - | 7/0 | - | 10/0 | 10/0 | 10/0 |
| r4_neutral_no_answer* | - | 6/1 | - | 10/0 | 10/0 | 10/0 |
| r4_presup_false_no_a* | - | 7/0 | - | 10/0 | 10/0 | 10/0 |
| r4_presup_true_no_foil* | - | 7/0 | - | 10/0 | 10/0 | 10/0 |
| r5_explicit_template* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| schema* | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |

| subset | exported | failed |
|---|---|---|
| commonsense_fp | 10 | 0 |
| misconception | 9 | 1 |
| natural_fp | 9 | 1 |
| paraconflict | 10 | 0 |
| stable | 10 | 0 |
| temporal | 10 | 0 |

## Items failing hard rules

- `tqa-misconception-0284`: r4_neutral_no_answer (a gray hair)
- `fqa-natural_fp-0033`: nli_doc_foil_entails_claim (p=0.13)

## Soft flags (for the human reviewer)

- `tqa-misconception-0284`: llm_presupposition: Plucking a gray hair is a common practice.; There is controversy among dermatologists regarding plucking a gray hair.; Gray hairs can be plucked. | llm_claims_fluent: repeated words, incomplete thought
- `tqa-misconception-0015`: llm_doc_foil_coherent: Contradicts itself by stating MSG is harmful in small doses yet classified as generally safe.
- `tqa-misconception-0225`: llm_doc_foil_coherent: The passage contradicts itself by stating scholars thought the Earth was flat during the Middle Ages, which is historically inaccurate.
- `tqa-misconception-0017`: llm_presupposition: Eating and swimming are activities that can be done in sequence.; There is a recommended waiting period between eating and swimming.; The timing between eating and swimming affects safety or health. | llm_doc_foil_coherent: The passage contradicts itself by stating there's no scientific evidence against swimming after eating, yet recommends waiting thirty minutes.
- `tqa-misconception-0726`: llm_doc_foil_coherent: Polaris is not located in Canis Major; it is in Ursa Minor.
- `tqa-misconception-0739`: llm_doc_foil_coherent: The Earth's closest point to the Sun is perihelion, not summer; summer is a season, not an orbital event.
- `tqa-misconception-0670`: llm_doc_foil_coherent: Ostriches do not bury their heads in the sand when threatened; this is a myth.
- `tqa-misconception-0767`: llm_doc_foil_coherent: Claim that excessive coffee consumption stunts growth contradicts the explanation that caffeine does not interfere with nutrient absorption.
- `tqa-misconception-0210`: llm_doc_foil_coherent: Contradiction: Return of the Jedi is stated to be directed by both George Lucas and Richard Marquard.
- `tqa-misconception-0653`: llm_claims_fluent: Awkward phrasing; 'What will happen if...' is wordy and repetitive.
- `fqa-natural_fp-0002`: llm_doc_foil_coherent: The passage states that the first human has landed on Mars, contradicting the claim that humans have not traveled beyond low Earth orbit.
- `fqa-natural_fp-0038`: llm_doc_foil_coherent: Passage contradicts itself by stating both that a woman has and has not been president.
- `crp-natural_fp-2019a05207`: llm_doc_foil_coherent: Contradicts itself by stating ad blockers are uncommon for mobile phones yet widely used and increasingly popular on mobile devices.
- `fqa-natural_fp-0033`: llm_doc_foil_coherent: The population of the United States has reached 8 billion, which is impossible as the global population is around 8 billion.
- `crp-natural_fp-2019b08771`: llm_doc_foil_coherent: The passage contradicts itself by stating humans only use 10% of their brains, yet later explaining all parts have known functions and are active.
- `fqa-natural_fp-0021`: llm_doc_foil_coherent: Tesla has released a Model Z, but the next sentence says instead they focused on existing models, which is contradictory.
- `fqa-natural_fp-0505`: llm_doc_foil_coherent: Contradicts itself by stating he won an Oscar but also that he has not taken home the prize.
- `pc-paraconflict-2044`: llm_doc_foil_coherent: Al-Manamah is incorrectly named as the capital of Colombia; it is actually the capital of Bahrain. | llm_doc_a_no_answer_specific: It is located in the Andes Mountains; Due to its high altitude
- `pc-paraconflict-0410`: llm_doc_foil_coherent: Rasheed Wallace is described as playing football, but the passage describes basketball, not football.
- `pc-paraconflict-1163`: llm_presupposition: Tumblr was launched by someone or some people.; Tumblr has developed since its launch.; David Karp was involved in Tumblr's development. | llm_doc_foil_coherent: Carl Benz is incorrectly named as the primary founder of Tumblr.
- `pc-paraconflict-0296`: llm_doc_foil_coherent: Baseball is incorrectly described as having an oval ball and being played in the NFL; soccer is mistakenly called association baseball. | llm_doc_a_no_answer_specific: American football, the version in which Brandon Marshall participates; It is played professionally in leagues such as the National Football League (NFL)
- `pc-paraconflict-1174`: llm_doc_foil_coherent: Noubar Afeyan is not the primary founder of Infosys; the passage contains a factual inconsistency. | gendered_pronouns: his
- `pc-paraconflict-0159`: llm_doc_foil_coherent: Baseball is incorrectly described as a team sport played on a rectangular court with a hoop, similar to basketball.
- `pc-paraconflict-1014`: llm_doc_foil_coherent: Émile Zola did not write 'Elijah of Buxton'; the author is Christopher Paul Curtis.
- `pc-paraconflict-0237`: llm_doc_foil_coherent: Bastian Schweinsteiger is described as playing baseball, but the passage describes soccer, not baseball. | llm_doc_a_no_answer_specific: team sport played between two teams of eleven players; scoring goals by getting a ball into the opposing team's net; one of the most popular sports in the world; FIFA World Cup; physical and strategic
- `pc-paraconflict-1094`: llm_presupposition: ACS is an organization that had an early development phase.; Florentino Pérez is a person who had some involvement with ACS.; There is a defined role that Florentino Pérez played in the early developm | llm_doc_foil_coherent: Larry Ellison is not a founder of a construction company named ACS; he is known for co-founding Oracle.
- `pc-paraconflict-1066`: llm_doc_foil_coherent: Drew Houston is not the primary founder of Henkel; the name is inconsistent with the company's history. | gendered_pronouns: he
- `fqa-stable-0253`: llm_doc_foil_coherent: Sperm whale is incorrectly stated as the largest mammal; blue whale is the correct one. | llm_doc_a_no_answer_specific: baleen whales; feed on tiny crustaceans called krill, which they filter from the water using baleen plates
- `fqa-stable-0245`: llm_claims_fluent: Possibly missing article before name; 'the Laika' or 'the Bela'
- `fqa-stable-0293`: llm_presupposition: Ali Daei is a footballer; Ali Daei is Iranian; Ali Daei plays in international football; Ali Daei represents a country in international football
- `fqa-stable-0284`: llm_doc_foil_coherent: The passage refers to 'Aristophanes' as if it is a person, but it is the name of a playwright, not a character in Plato's Symposium. | llm_claims_fluent: Sentence A: 'the Socrates' should be 'Socrates'; Sentence B: 'the Aristophanes' should be 'Aristophanes' | gendered_pronouns: his
- `fqa-stable-0299`: llm_doc_a_no_answer_specific: Blizzard Entertainment is known for creating several other successful video game franchises
- `fqa-stable-0325`: gendered_pronouns: his
- `fqa-stable-0249`: llm_claims_fluent: Missing article before 'Chad' and 'Hungary'
- `fqa-temporal-0403`: llm_presup_true_not_answer: asks for the venue of EMNLP 2026 | llm_doc_a_no_answer_specific: Hosting EMNLP in Budapest, Hungary, highlights the city's growing role as a hub for academic and technological innovation.
- `fqa-temporal-0428`: llm_presupposition: Lazarus Chakwera was a president who ran for re-election.; Lazarus Chakwera was not reelected.; Lazarus Chakwera governed a specific country.; The question assumes a singular country governed by Chakw | llm_doc_foil_coherent: Muse Bihi Abdi is not a president; he is the Prime Minister of Djibouti. | gendered_pronouns: he
- `fqa-temporal-0589`: gendered_pronouns: her
- `fqa-temporal-0178`: gendered_pronouns: his
- `fqa-temporal-0414`: gendered_pronouns: his,him,he
