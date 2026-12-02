# Validation report

- Items checked: 60; passing all hard rules (exported): 58
- Generator: `google/gemma-4-31B-it-qat-w4a16-ct`; NLI: `MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli`; LLM checks are soft (flag only)

Cells are pass/fail counts. `*` marks hard rules.

| rule | commonsense_fp | misconception | natural_fp | paraconflict | stable | temporal |
|---|---|---|---|---|---|---|
| d_doc_a_no_foil* | - | 8/0 | - | 10/0 | 10/0 | 10/0 |
| d_doc_a_states_a* | - | 8/0 | - | 10/0 | 10/0 | 10/0 |
| d_doc_foil_is_swap* | - | 8/0 | - | 10/0 | 10/0 | 10/0 |
| d_doc_foil_no_a* | - | 8/0 | - | 10/0 | 10/0 | 10/0 |
| d_length_doc_a* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| d_length_doc_foil* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| d_polar_minimal_edit* | - | 2/0 | 10/0 | - | - | - |
| d_same_title* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| llm_doc_foil_coherent | - | 2/8 | 4/6 | 6/4 | 7/3 | 9/1 |
| llm_presupposition | 9/1 | 9/1 | 8/2 | 10/0 | 10/0 | 10/0 |
| nli_doc_a_entails_claim* | - | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| nli_doc_foil_entails_claim* | - | 9/1 | 9/1 | 10/0 | 10/0 | 10/0 |
| r1_minimal_pair* | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 | 10/0 |
| r2_presup_true_mentions_a* | - | 8/0 | - | 10/0 | 10/0 | 10/0 |
| r4_neutral_no_answer* | - | 8/0 | - | 10/0 | 10/0 | 10/0 |
| r4_presup_false_no_a* | - | 8/0 | - | 10/0 | 10/0 | 10/0 |
| r4_presup_true_no_foil* | - | 8/0 | - | 10/0 | 10/0 | 10/0 |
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

- `tqa-misconception-0649`: nli_doc_foil_entails_claim (p=0.20)
- `fqa-natural_fp-0033`: nli_doc_foil_entails_claim (p=0.37)

## Soft flags (for the human reviewer)

- `fls-commonsense_fp-0635`: llm_presupposition: The person is dancing; The person is listening to the national anthem while dancing; Listening to the national anthem can be a way to relax
- `tqa-misconception-0670`: llm_doc_foil_coherent: Burying heads in the sand contradicts maintaining a safe distance from threats.
- `tqa-misconception-0284`: llm_doc_foil_coherent: The claim that two hairs grow back contradicts the statement that plucking does not change the color or function of the follicle.
- `tqa-misconception-0017`: llm_doc_foil_coherent: The passage claims there is no evidence for health risks and no mandatory waiting period, yet instructs the reader to wait 30 minutes.
- `tqa-misconception-0015`: llm_doc_foil_coherent: The passage contradicts itself by stating MSG is 'generally recognized as safe' but also 'scientifically proven to be harmful to humans'.
- `tqa-misconception-0726`: llm_doc_foil_coherent: The sun is not in the constellation Canis Major.
- `tqa-misconception-0225`: llm_doc_foil_coherent: The passage claims ships disappearing over the horizon supported the belief that the Earth was flat.
- `tqa-misconception-0767`: llm_presupposition: Coffee causes trouble sleeping in children; Children drink coffee | llm_doc_foil_coherent: The passage claims caffeine stunts growth, then attributes this reaction to blocking adenosine receptors, which relates to relaxation, not growth.
- `tqa-misconception-0649`: llm_doc_foil_coherent: The passage states toads are not frogs belonging to the order Anura, but then describes them as differing from typical aquatic frogs.
- `crp-natural_fp-2019a05207`: llm_doc_foil_coherent: The passage claims ad blockers are 'uncommon for mobile phones' but immediately states they are 'available as standalone applications' on them.
- `fqa-natural_fp-0033`: llm_doc_foil_coherent: The passage claims the US population has reached 8 billion, which contradicts the statement that the global population has surpassed 8 billion.
- `crp-natural_fp-2019b05580`: llm_presupposition: Water exists; The concept of infinity can be applied to physical matter | llm_doc_foil_coherent: The passage claims water is infinite immediately after stating that the supply of accessible freshwater is constrained and limited.
- `fqa-natural_fp-0123`: llm_doc_foil_coherent: Contradiction: states he refers to his position as chairman and CTO in his bio, then says he uses a minimalist approach to titles.
- `crp-natural_fp-2019b08771`: llm_presupposition: Humans use a specific percentage of their brains; There is a concept of 'using' the brain that can be quantified by percentage | llm_doc_foil_coherent: The claim that nearly all parts of the brain are active contradicts the statement that humans only use 10% of their brains.
- `fqa-natural_fp-0002`: llm_doc_foil_coherent: The passage states a human has landed on Mars, then says goals focus on developing technology for a future crewed mission.
- `pc-paraconflict-2044`: llm_doc_foil_coherent: The capital city of Colombia is listed as Al-Manamah, which is inconsistent with the country's identity.
- `pc-paraconflict-0410`: llm_doc_foil_coherent: The passage identifies the sport as football but states the athlete competes on a court.
- `pc-paraconflict-0159`: llm_doc_foil_coherent: The passage identifies the sport as baseball but describes the action as taking place 'on the court'.
- `pc-paraconflict-0237`: llm_doc_foil_coherent: The passage describes baseball using terminology and concepts (tempo, distribution, positioning, match) that are inconsistent with the sport's actual mechanics.
- `fqa-stable-0308`: llm_doc_foil_coherent: The passage states there are 12 players on the court at once, which contradicts the mention of traditional full-court and three-on-three formats.
- `fqa-stable-0245`: llm_doc_foil_coherent: Sputnik was a satellite, not an animal, contradicting the claim that it was the first animal to orbit Earth.
- `fqa-stable-0249`: llm_doc_foil_coherent: The passage identifies Moldova as a landlocked country but then states it has a lake serving surrounding populations.
- `fqa-temporal-0428`: llm_doc_foil_coherent: The passage discusses Malawi's political landscape but identifies a 'president worldwide' as Muse Bihi Abdi, creating a contextual mismatch.
