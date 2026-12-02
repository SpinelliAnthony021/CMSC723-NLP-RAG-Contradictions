# Validation report

- Items checked: 60; passing all hard rules (exported): 58
- Generator: `google/gemma-4-31B-it-qat-w4a16-ct`; NLI: `MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli`; LLM checks are soft (flag only)

Cells are pass/fail counts. `*` marks hard rules.

| rule | commonsense_fp | misconception | natural_fp | paraconflict | stable | temporal |
|---|---|---|---|---|---|---|
| d_doc_a_no_foil* | - | 6/0 | - | 10/0 | 10/0 | 10/0 |
| d_doc_a_states_a* | - | 6/0 | - | 10/0 | 10/0 | 10/0 |
| d_doc_foil_is_swap* | - | 6/0 | - | 10/0 | 10/0 | 10/0 |
| d_doc_foil_no_a* | - | 6/0 | - | 10/0 | 10/0 | 10/0 |
| d_length_doc_a* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| d_length_doc_foil* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| d_no_hedge* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| d_polar_minimal_edit* | - | 4/0 | 10/0 | - | - | - |
| d_same_title* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| gendered_pronouns | - | 6/0 | - | 9/1 | 10/0 | 10/0 |
| llm_claims_fluent | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| llm_doc_a_no_answer_specific | - | 2/4 | - | 6/4 | 7/3 | 10/0 |
| llm_doc_foil_coherent | - | 4/6 | 5/5 | 6/4 | 9/1 | 10/0 |
| llm_presup_true_not_answer | - | 6/0 | - | 10/0 | 10/0 | 10/0 |
| llm_presupposition | 9/1 | 9/1 | 10/0 | 9/1 | 10/0 | 9/1 |
| nli_doc_a_entails_claim* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| nli_doc_foil_entails_claim* | - | 10/0 | 9/1 | 10/0 | 10/0 | 10/0 |
| r1_minimal_pair* | 10/0 | 9/1 | 10/0 | 10/0 | 10/0 | 10/0 |
| r2_presup_true_mentions_a* | - | 6/0 | - | 10/0 | 10/0 | 10/0 |
| r4_neutral_no_answer* | - | 6/0 | - | 10/0 | 10/0 | 10/0 |
| r4_presup_false_no_a* | - | 6/0 | - | 10/0 | 10/0 | 10/0 |
| r4_presup_true_no_foil* | - | 6/0 | - | 10/0 | 10/0 | 10/0 |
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

- `tqa-misconception-0416`: r1_minimal_pair (difflib=0.59)
- `fqa-natural_fp-0033`: nli_doc_foil_entails_claim (p=0.40)

## Soft flags (for the human reviewer)

- `fls-commonsense_fp-0635`: llm_presupposition: The person is dancing; The person is listening to the national anthem while dancing; Listening to the national anthem can be a way to relax
- `tqa-misconception-0670`: llm_doc_foil_coherent: The passage claims ostriches bury their heads in the sand when threatened, but later states high speed is their primary defense mechanism. | llm_doc_a_no_answer_specific: Maintaining a high speed is a primary defense mechanism for these birds to avoid danger.
- `tqa-misconception-0015`: llm_doc_foil_coherent: The passage describes MSG as a flavor enhancer used globally, but then claims it is scientifically proven to be harmful in small doses.
- `tqa-misconception-0726`: llm_doc_foil_coherent: The Sun is described as the brightest star in the night sky, but it is not visible at night.
- `tqa-misconception-0225`: llm_doc_foil_coherent: The passage claims a flat Earth model was based on lunar eclipses and star movement, which are evidence of a spherical Earth. | llm_doc_a_no_answer_specific: observations of lunar eclipses and the movement of stars across different latitudes; spherical world; conceptualization of the globe
- `tqa-misconception-0284`: llm_doc_foil_coherent: The claim that plucking a gray hair causes more to grow contradicts the statement that the follicle produces a single hair shaft.
- `tqa-misconception-0767`: llm_presupposition: Coffee causes trouble sleeping in children.; Children drink coffee. | llm_doc_a_no_answer_specific: blocks adenosine receptors in the brain, which prevents the natural onset of drowsiness; Maintaining a consistent sleep schedule is critical for cognitive development, memory consolidation, and physic
- `tqa-misconception-0739`: llm_doc_a_no_answer_specific: This point in the orbital path is known as perihelion
- `tqa-misconception-0416`: llm_doc_foil_coherent: The conclusion that Al Gore invented the Internet contradicts the preceding statement that it evolved through collaborative efforts of many scientists and agencies.
- `fqa-natural_fp-0033`: llm_doc_foil_coherent: The population of 8 billion contradicts the description of the United States as a country of fifty states in North America.
- `crp-natural_fp-2019a05207`: llm_doc_foil_coherent: The passage states ad blockers are uncommon for mobile phones, then immediately describes various implementations for mobile operating systems.
- `fqa-natural_fp-0002`: llm_doc_foil_coherent: The passage states a human has landed on Mars, but then discusses preparing for future crewed expeditions.
- `fqa-natural_fp-0506`: llm_doc_foil_coherent: The passage contradicts itself by stating Election Day is a federal holiday while also mentioning states implement laws to make it a holiday.
- `fqa-natural_fp-0001`: llm_doc_foil_coherent: The passage mentions a third child without previously establishing that he has any children.
- `pc-paraconflict-0410`: llm_doc_foil_coherent: The passage defines football as shooting a ball through a hoop on a court, which is a contradiction in terms. | llm_doc_a_no_answer_specific: shooting a ball through a raised hoop; on the court
- `pc-paraconflict-0296`: llm_doc_foil_coherent: The passage describes the rules and equipment of American football while calling the sport baseball. | llm_doc_a_no_answer_specific: move an oval ball down a field to a designated end zone; strategic plays, physical contact; safety equipment such as helmets and pads is mandatory for all players
- `pc-paraconflict-0159`: llm_doc_foil_coherent: The passage describes baseball as involving shooting a ball through a hoop to score points on a court. | llm_doc_a_no_answer_specific: shooting a ball through a raised hoop; control the court and defend the goal
- `pc-paraconflict-0237`: llm_doc_foil_coherent: The passage describes the rules and field of soccer while calling the sport baseball. | llm_doc_a_no_answer_specific: two teams competing to move a ball into a goal using any part of the body except the arms and hands; played on a rectangular grass field
- `pc-paraconflict-1094`: gendered_pronouns: his
- `pc-paraconflict-1066`: llm_presupposition: There is a person named Fritz Henkel; Fritz Henkel has a birth year
- `fqa-stable-0300`: llm_doc_a_no_answer_specific: a specialized salt gland that allows for survival in marine environments; coastal regions; ability to thrive in diverse salinity levels
- `fqa-stable-0249`: llm_doc_foil_coherent: Moldova is described as a landlocked nation in North Central Africa containing the Sahara Desert. | llm_doc_a_no_answer_specific: landlocked nation is located in North Central Africa; characterized by a diverse geography that includes the Sahara Desert in the north and tropical savannas in the south; critical crossroads between
- `fqa-stable-0284`: llm_doc_a_no_answer_specific: central focus of many dialogues written by Plato; the Socratic method
- `fqa-temporal-0589`: llm_presupposition: Jessica Sanchez performed during the finale of the most recent season of America's Got Talent; There have been seasons of America's Got Talent; Jessica Sanchez is a contestant on America's Got Talent
