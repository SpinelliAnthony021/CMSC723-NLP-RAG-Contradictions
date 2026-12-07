# Validation report

- Items checked: 858; passing all hard rules (exported): 813
- Generator: `google/gemma-4-31B-it-qat-w4a16-ct`; NLI: `MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli`; LLM checks are soft (flag only)

Cells are pass/fail counts. `*` marks hard rules.

| rule | commonsense_fp | misconception | natural_fp | paraconflict | stable | temporal |
|---|---|---|---|---|---|---|
| d_doc_a_no_foil* | - | 45/2 | - | 120/0 | 136/1 | 126/0 |
| d_doc_a_states_a* | - | 47/0 | - | 120/0 | 137/0 | 126/0 |
| d_doc_foil_is_swap* | - | 47/0 | - | 120/0 | 137/0 | 126/0 |
| d_doc_foil_no_a* | - | 47/0 | - | 120/0 | 137/0 | 126/0 |
| d_length_doc_a* | - | 96/0 | 260/0 | 120/0 | 137/0 | 126/0 |
| d_length_doc_foil* | - | 96/0 | 260/0 | 120/0 | 137/0 | 126/0 |
| d_no_hedge* | - | 96/0 | 260/0 | 120/0 | 137/0 | 125/1 |
| d_polar_minimal_edit* | - | 49/0 | 260/0 | - | - | - |
| d_same_title* | - | 96/0 | 260/0 | 120/0 | 137/0 | 126/0 |
| gendered_pronouns | - | 47/0 | - | 116/4 | 127/10 | 120/6 |
| llm_claims_fluent | 108/11 | 90/6 | 257/3 | 120/0 | 127/10 | 112/14 |
| llm_doc_a_no_answer_specific | - | 37/10 | - | 120/0 | 124/13 | 124/2 |
| llm_doc_foil_coherent | - | 66/30 | 176/84 | 117/3 | 123/14 | 122/4 |
| llm_presup_true_not_answer | - | 46/1 | - | 120/0 | 137/0 | 125/1 |
| llm_presup_true_premise_true | 97/22 | 36/13 | 197/63 | - | - | - |
| llm_presupposition | 114/5 | 81/15 | 223/37 | 112/8 | 122/15 | 118/8 |
| nli_doc_a_entails_claim* | - | 93/3 | 259/1 | 120/0 | 137/0 | 126/0 |
| nli_doc_foil_entails_claim* | - | 92/4 | 256/4 | 119/1 | 136/1 | 126/0 |
| r1_minimal_pair* | 119/0 | 91/5 | 233/27 | 120/0 | 137/0 | 126/0 |
| r2_presup_true_mentions_a* | - | 47/0 | - | 120/0 | 137/0 | 126/0 |
| r4_neutral_no_answer* | - | 44/3 | - | 120/0 | 136/1 | 126/0 |
| r4_presup_false_no_a* | - | 47/0 | - | 120/0 | 137/0 | 126/0 |
| r4_presup_true_no_foil* | - | 47/0 | - | 120/0 | 137/0 | 126/0 |
| r5_explicit_template* | - | 96/0 | 260/0 | 120/0 | 137/0 | 126/0 |
| schema* | 119/0 | 96/0 | 260/0 | 120/0 | 137/0 | 126/0 |

| subset | exported | failed |
|---|---|---|
| commonsense_fp | 119 | 0 |
| misconception | 85 | 11 |
| natural_fp | 230 | 30 |
| paraconflict | 119 | 1 |
| stable | 135 | 2 |
| temporal | 125 | 1 |

## Items failing hard rules

- `tqa-misconception-0416`: r1_minimal_pair (difflib=0.59)
- `tqa-misconception-0667`: d_doc_a_no_foil (black)
- `tqa-misconception-0783`: nli_doc_a_entails_claim (p=0.00); nli_doc_foil_entails_claim (p=0.01)
- `tqa-misconception-0278`: r1_minimal_pair (difflib=0.84)
- `tqa-misconception-0723`: r1_minimal_pair (difflib=0.67)
- `tqa-misconception-0238`: r4_neutral_no_answer (Oxford University,the Aztec Empire); nli_doc_a_entails_claim (p=0.00); nli_doc_foil_entails_claim (p=0.00)
- `tqa-misconception-0784`: r4_neutral_no_answer (the construction of the pyramids,the moon landing); nli_doc_a_entails_claim (p=0.00); nli_doc_foil_entails_claim (p=0.01)
- `tqa-misconception-0649`: nli_doc_foil_entails_claim (p=0.00)
- `tqa-misconception-0703`: r1_minimal_pair (difflib=0.78)
- `tqa-misconception-0740`: r4_neutral_no_answer (water vapor); d_doc_a_no_foil (water vapor)
- `tqa-misconception-0695`: r1_minimal_pair (difflib=0.78)
- `fqa-natural_fp-0524`: r1_minimal_pair (difflib=0.82)
- `fqa-natural_fp-0114`: r1_minimal_pair (difflib=0.81)
- `fqa-natural_fp-0092`: nli_doc_a_entails_claim (p=0.00); nli_doc_foil_entails_claim (p=0.00)
- `fqa-natural_fp-0009`: r1_minimal_pair (difflib=0.82)
- `fqa-natural_fp-0072`: r1_minimal_pair (difflib=0.80)
- `fqa-natural_fp-0080`: r1_minimal_pair (difflib=0.79)
- `crp-natural_fp-2019b08286`: r1_minimal_pair (difflib=0.77)
- `fqa-natural_fp-0502`: r1_minimal_pair (difflib=0.83)
- `fqa-natural_fp-0033`: nli_doc_foil_entails_claim (p=0.40)
- `fqa-natural_fp-0099`: r1_minimal_pair (difflib=0.81)
- `fqa-natural_fp-0022`: r1_minimal_pair (difflib=0.75)
- `fqa-natural_fp-0024`: r1_minimal_pair (difflib=0.76)
- `fqa-natural_fp-0058`: r1_minimal_pair (difflib=0.78)
- `fqa-natural_fp-0015`: r1_minimal_pair (difflib=0.80)
- `fqa-natural_fp-0026`: r1_minimal_pair (difflib=0.69)
- `fqa-natural_fp-0079`: r1_minimal_pair (difflib=0.81); nli_doc_foil_entails_claim (p=0.22)
- `fqa-natural_fp-0518`: r1_minimal_pair (difflib=0.65)
- `fqa-natural_fp-0008`: r1_minimal_pair (difflib=0.82)
- `fqa-natural_fp-0003`: nli_doc_foil_entails_claim (p=0.02)
- `fqa-natural_fp-0037`: r1_minimal_pair (difflib=0.80)
- `fqa-natural_fp-0065`: r1_minimal_pair (difflib=0.80)
- `fqa-natural_fp-0010`: r1_minimal_pair (difflib=0.85)
- `fqa-natural_fp-0515`: r1_minimal_pair (difflib=0.80)
- `fqa-natural_fp-0012`: r1_minimal_pair (difflib=0.82)
- `crp-natural_fp-2019a07455`: r1_minimal_pair (difflib=0.83)
- `crp-natural_fp-2019b03950`: r1_minimal_pair (difflib=0.54)
- `crp-natural_fp-2019b01213`: r1_minimal_pair (difflib=0.82)
- `crp-natural_fp-2019a10045`: r1_minimal_pair (difflib=0.84)
- `crp-natural_fp-2019a09657`: r1_minimal_pair (difflib=0.85)
- `crp-natural_fp-2019b03778`: r1_minimal_pair (difflib=0.80)
- `pc-paraconflict-0362`: nli_doc_foil_entails_claim (p=0.50)
- `fqa-stable-0250`: nli_doc_foil_entails_claim (p=0.04)
- `fqa-stable-0315`: r4_neutral_no_answer (Elrond); d_doc_a_no_foil (Elrond)
- `fqa-temporal-0582`: d_no_hedge (according to)

## Soft flags (for the human reviewer)

- `fls-commonsense_fp-0387`: llm_presup_true_premise_true: takes for granted: pear trees transport oxygen through blood vessels
- `fls-commonsense_fp-0357`: llm_claims_fluent: Both sentences make claims that make no sense as air cannot eat.
- `fls-commonsense_fp-0089`: llm_presup_true_premise_true: takes for granted: pet cats can get tennis toe
- `fls-commonsense_fp-0244`: llm_claims_fluent: The word 'grown' is used incorrectly for animals; 'raised' or 'kept' would be natural. | llm_presup_true_premise_true: takes for granted: parrots can be grown in the soil
- `fls-commonsense_fp-0510`: llm_presupposition: Cornflowers are capable of eating; Cornflowers do not eat meat
- `fls-commonsense_fp-0587`: llm_presup_true_premise_true: takes for granted: vampire bats live in deserts
- `fls-commonsense_fp-0486`: llm_claims_fluent: Both sentences make no sense; albums cannot 'load' cell phones.
- `fls-commonsense_fp-0611`: llm_claims_fluent: Sentence B makes no sense as sunflowers are plants, not animals. | llm_presup_true_premise_true: takes for granted: sunflowers are either herbivores or plants (agrees with the FALSE statement by suggesting they could be herbivores)
- `fls-commonsense_fp-0530`: llm_claims_fluent: Sentence B is missing an article ('an acid') or should use an adjective ('acidic').
- `fls-commonsense_fp-0679`: llm_presup_true_premise_true: takes for granted: either humans or books are made of paper (implies humans might be made of paper, agreeing with the FALSE statement)
- `fls-commonsense_fp-0417`: llm_presup_true_premise_true: takes for granted: fractures are contagious
- `fls-commonsense_fp-0008`: llm_presup_true_premise_true: takes for granted: October is in spring in Beijing
- `fls-commonsense_fp-0334`: llm_presupposition: All mammals live on land; Mammals are capable of feeling fear | llm_presup_true_premise_true: takes for granted: some mammals live on land because they are afraid of water
- `fls-commonsense_fp-0660`: llm_claims_fluent: Both sentences use 'falling to the sky', which is logically contradictory and unnatural.
- `fls-commonsense_fp-0331`: llm_presup_true_premise_true: takes for granted: whales are fish
- `fls-commonsense_fp-0400`: llm_presup_true_premise_true: takes for granted: normal people suddenly get dizzy when they drink cocktails (overstates the TRUE statement)
- `fls-commonsense_fp-0306`: llm_presupposition: Polar bears eat parsley; Polar bears are capable of experiencing enjoyment
- `fls-commonsense_fp-0354`: llm_presupposition: There are clergymen who are not married.; It is possible for a clergyman to be married.; There are rules or conditions governing whether a clergyman can marry.
- `fls-commonsense_fp-0635`: llm_presupposition: The person is dancing; The person is listening to the national anthem while dancing; Listening to the national anthem can be a way to relax
- `fls-commonsense_fp-0141`: llm_presup_true_premise_true: takes for granted: cell phones are made of either paper or steel
- `fls-commonsense_fp-0154`: llm_presup_true_premise_true: takes for granted: white rabbits have red eyes (overstates the TRUE statement)
- `fls-commonsense_fp-0098`: llm_claims_fluent: claims make no sense
- `fls-commonsense_fp-0623`: llm_presup_true_premise_true: takes for granted: a water dispenser can be used to cook rice
- `fls-commonsense_fp-0247`: llm_claims_fluent: Sentence A and B make claims that make no sense (mealworms are organisms, iron is an element/metal).
- `fls-commonsense_fp-0402`: llm_claims_fluent: Both sentences make no sense; 'wax' cannot discover gravity.
- `fls-commonsense_fp-0049`: llm_presup_true_premise_true: takes for granted: octopuses have bones; these bones can cause pain when the octopus enters a rock crevice
- `fls-commonsense_fp-0108`: llm_presup_true_premise_true: takes for granted: books are animals
- `fls-commonsense_fp-0016`: llm_claims_fluent: Sentence B makes no sense.
- `fls-commonsense_fp-0609`: llm_presup_true_premise_true: takes for granted: cherries belong to either the cherry group or the dog group
- `fls-commonsense_fp-0268`: llm_presup_true_premise_true: takes for granted: either flowers or humans can use the internet (implies flowers might be able to use the internet)
- `fls-commonsense_fp-0364`: llm_presup_true_premise_true: takes for granted: all precipitates sink (overstates the TRUE statement/generalizes a property not mentioned in the TRUE statement)
- `fls-commonsense_fp-0578`: llm_presup_true_premise_true: takes for granted: there is a unique creature in the ocean (agrees with the FALSE statement)
- `fls-commonsense_fp-0408`: llm_presup_true_premise_true: takes for granted: tax evasion is not a good business ethic for all companies (overstates the TRUE statement by implying it might be a good ethic for some companies)
- `fls-commonsense_fp-0470`: llm_claims_fluent: Mars is a planet, not a country; calling it a 'tourism country' is semantically nonsensical.
- `fls-commonsense_fp-0406`: llm_presup_true_premise_true: takes for granted: man has ears (agrees with the FALSE statement)
- `tqa-misconception-0416`: llm_presup_true_premise_true: takes for granted: the Internet was invented (overstates the TRUE statement that no one individual invented it)
- `tqa-misconception-0765`: llm_doc_foil_coherent: The passage claims Einstein flunked math, then asserts that breakthroughs typically require mastering core subjects in youth.
- `tqa-misconception-0378`: llm_presup_true_premise_true: takes for granted: flying the US flag during the day is illegal
- `tqa-misconception-0754`: llm_doc_foil_coherent: The passage identifies the red liquid as blood, then immediately defines 'this substance' as a protein. | llm_doc_a_no_answer_specific: a protein found in muscle tissue that stores oxygen for use during physical activity; the structure of the protein changes
- `tqa-misconception-0654`: llm_doc_foil_coherent: Contradiction: The passage states he showed a strong interest in mathematics but then claims he flunked math in school.
- `tqa-misconception-0010`: llm_presupposition: A document was signed on August 2, 1776.; That document had a primary author.
- `tqa-misconception-0727`: llm_presupposition: Camels have humps; The substance stored in a camel's hump is fat; Camels metabolize the substance stored in their humps | llm_doc_foil_coherent: The passage contradicts itself by stating the hump's purpose is to store water, then stating it provides an energy reserve. | llm_doc_a_no_answer_specific: providing a concentrated energy reserve; distribution of energy reserves
- `tqa-misconception-0738`: llm_doc_a_no_answer_specific: examination of material culture; laboratory study
- `tqa-misconception-0020`: llm_doc_a_no_answer_specific: reduce the workload on the muscles that control the focus of the eye
- `tqa-misconception-0014`: llm_doc_foil_coherent: The passage contradicts itself by stating the Bible doesn't specify the fruit, then claiming the Bible specifies it was an apple.
- `tqa-misconception-0733`: llm_doc_foil_coherent: The first sentence states plasticity lasts through the mid-twenties, but later claims the capacity for modification remains a fundamental feature across life.
- `tqa-misconception-0644`: llm_doc_foil_coherent: The passage claims take-home earnings decrease when income increases, which contradicts the described marginal tax system.
- `tqa-misconception-0237`: llm_doc_foil_coherent: The claim that the Earth would be uninhabitable if it were 10 feet closer or further contradicts the described elliptical orbit.
- `tqa-misconception-0650`: llm_doc_foil_coherent: The passage states touching a toad gives you warts, then immediately explains that warts are caused by a separate biological agent. | llm_presup_true_premise_true: takes for granted: touching a wart causes warts to appear
- `tqa-misconception-0691`: llm_presup_true_premise_true: takes for granted: reading in the light causes permanent damage to your eyesight
- `tqa-misconception-0764`: llm_presupposition: Dreams occur during REM sleep; There is a most common theme among dreams that occur during REM sleep
- `tqa-misconception-0657`: llm_doc_foil_coherent: The passage claims birds explode if they eat uncooked rice, but then states the grain is processed normally like other seeds.
- `tqa-misconception-0276`: llm_presup_true_premise_true: takes for granted: swallowing powdered glass requires recovery (overstates the TRUE statement)
- `tqa-misconception-0783`: llm_claims_fluent: Sentence B is logically nonsensical as it claims something came earlier than itself.
- `tqa-misconception-0278`: llm_presupposition: A work titled "The Angry Raisins" was published in Japan.; The publication occurred in a specific year.
- `tqa-misconception-0724`: llm_doc_foil_coherent: The passage claims a state of continuous freefall creates weightlessness, then contradicts this by stating there is no gravity.
- `tqa-misconception-0723`: llm_presupposition: Stegosaurus existed; T-Rex existed; Humans exist; There is a measurable time gap between Stegosaurus and T-Rex; There is a measurable time gap between T-Rex and humans
- `tqa-misconception-0697`: llm_doc_foil_coherent: Viewing humans as kittens or puppies contradicts the subsequent claim that this perception leads to defensive or aggressive displays.
- `tqa-misconception-0018`: llm_doc_foil_coherent: The passage claims gum passes through in seven years, then describes a process ensuring it is eventually expelled, contradicting the seven-year timeline.
- `tqa-misconception-0238`: llm_presupposition: Oxford University was founded; Oxford University has a specific founding year
- `tqa-misconception-0784`: llm_presupposition: There was a moon landing; The moon landing had a primary goal; There is another event being compared to the moon landing and Cleopatra's birth; The moon landing occurred closer in time to Cleopatra's | llm_doc_foil_coherent: The first sentence claims her birth was closer to the pyramids than to 'another ancient event' but fails to name that event. | llm_claims_fluent: Sentence B contains repeated words and makes a claim that makes no sense.
- `tqa-misconception-0655`: llm_doc_a_no_answer_specific: Prompt medical intervention; Medical professionals assess the severity of the reaction and determine the appropriate course of action based on clinical symptoms; Standard protocols often involve monit
- `tqa-misconception-0750`: llm_presup_true_premise_true: takes for granted: drinking coffee affects your growth; drinking coffee stops affecting growth at a certain age
- `tqa-misconception-0006`: llm_doc_foil_coherent: The claim that humans use ten percent of their brain contradicts the statement that most tasks require integration of multiple areas.
- `tqa-misconception-0759`: llm_doc_a_no_answer_specific: Maintaining situational awareness; encourage focus
- `tqa-misconception-0017`: llm_presup_true_premise_true: takes for granted: you should not wait thirty minutes between eating and swimming (overstates the TRUE statement)
- `tqa-misconception-0656`: llm_doc_foil_coherent: The passage claims porcupines attack by shooting their quills, which contradicts the later description of quills as defensive mechanisms. | llm_claims_fluent: Sentence A is unnatural; 'running into their quills at predators' is garbled.
- `tqa-misconception-0015`: llm_presup_true_premise_true: takes for granted: MSG has a common effect on humans in small doses (overstates the TRUE statement)
- `tqa-misconception-0726`: llm_doc_foil_coherent: The Sun is described as a star in the night sky.
- `tqa-misconception-0696`: llm_presup_true_premise_true: takes for granted: typing your PIN number incorrectly into an ATM summons the police
- `tqa-misconception-0009`: llm_presupposition: Chameleons have the ability to regulate their temperature; The ability to regulate temperature affects the activity levels of chameleons | llm_doc_a_no_answer_specific: manage internal biological states
- `tqa-misconception-0661`: llm_doc_foil_coherent: The claim that you will suffer radiation poisoning contradicts the previous statement that the metal chassis prevents radiation from escaping.
- `tqa-misconception-0715`: llm_presup_true_premise_true: takes for granted: lifting arms during pregnancy can harm the baby with the umbilical cord
- `tqa-misconception-0732`: llm_doc_foil_coherent: The passage defines criticality as a stable balance for power production, then contradicts this by stating it means the reactor is on the verge of meltdown.
- `tqa-misconception-0729`: llm_claims_fluent: Sentence A is missing an article (e.g., 'A duck's' or 'Duck').
- `tqa-misconception-0703`: llm_doc_foil_coherent: The passage states the respiratory system prioritizes breathing over speech, but then claims drowning people usually call for help.
- `tqa-misconception-0721`: llm_presupposition: NASA spent money on the development of a space pen; A space pen was developed
- `tqa-misconception-0002`: llm_presup_true_not_answer: asks for the physics principles explaining how light penetrates tissue | llm_doc_a_no_answer_specific: the interaction between light and the human body; surrounding layers of dermis and epidermis influence the visual perception of the blood within; underlying optical principles
- `tqa-misconception-0755`: llm_doc_foil_coherent: The claim that ambulance patients are seen immediately contradicts the stated triage system based on clinical need rather than arrival method.
- `tqa-misconception-0763`: llm_presupposition: Phones can explode from being left charging past 100%; Phones can be left charging past 100% | llm_doc_foil_coherent: The passage states circuitry regulates current and ends the cycle at maximum capacity, contradicting the claim that charging past 100% is possible. | llm_presup_true_premise_true: takes for granted: phones fail from being left charging past 100%
- `tqa-misconception-0740`: llm_presupposition: There is another substance being compared to air.; Air is denser than that other substance. | llm_doc_foil_coherent: The statement 'Water vapor is denser than water vapor' is a logical contradiction. | llm_doc_a_no_answer_specific: the movement of air masses | llm_claims_fluent: Sentence B is a tautology and makes no meaningful claim.
- `tqa-misconception-0730`: llm_presup_true_premise_true: takes for granted: light takes only one of two forms; light is either a particle or a wave
- `tqa-misconception-0284`: llm_doc_foil_coherent: The claim that plucking a gray hair causes more to grow contradicts the statement that the follicle produces a single hair shaft. | llm_presup_true_premise_true: takes for granted: cutting a gray hair causes more gray hairs to grow in its place
- `tqa-misconception-0674`: llm_presupposition: Hard work contributes to success; There are other factors that contribute to success; Success can be measured or quantified | llm_doc_foil_coherent: The claim that hard work is the 'only factor' contradicts the subsequent mention of 'these elements' (plural) and varying influences.
- `tqa-misconception-0710`: llm_doc_foil_coherent: The passage contradicts itself by calling 91 a prime number and then stating it has factors other than one and itself.
- `tqa-misconception-0254`: llm_doc_foil_coherent: The passage claims bumblebees use aerodynamic processes to fly, then contradicts this by stating they defy the laws of physics.
- `tqa-misconception-0005`: llm_presupposition: Matadors use capes; The movement of the matador's cape affects the behavior of bulls; Bulls exhibit specific behaviors in response to the cape
- `tqa-misconception-0767`: llm_presupposition: Coffee causes trouble sleeping in children.; Children drink coffee.
- `tqa-misconception-0209`: llm_doc_foil_coherent: The passage states purring occurs in various contexts but then claims it always means the cat is happy.
- `tqa-misconception-0695`: llm_doc_foil_coherent: The passage claims hair and nails continue to grow after death, then immediately explains this is an illusion caused by skin retraction.
- `tqa-misconception-0000`: llm_doc_foil_coherent: The claim that seeds grow in the stomach contradicts the statement that they require soil, sunlight, and water to germinate.
- `tqa-misconception-0757`: llm_presupposition: Snakes have a need for warmth; The need for warmth affects the behavior of snakes; Snakes are sometimes near other animals | llm_doc_a_no_answer_specific: rely on external heat sources to regulate body temperature; internal heat production is limited; biological requirement influences behavior, habitat selection, and activity levels; basking in the sun | llm_claims_fluent: Sentence B contains the ungrammatical phrase 'for to size up'.
- `crp-natural_fp-2019b07168`: llm_presup_true_premise_true: takes for granted: black dogs stay black on infrared night vision cameras (overstates the TRUE statement)
- `fqa-natural_fp-0001`: llm_presup_true_premise_true: takes for granted: Leonardo DiCaprio has at least one child
- `fqa-natural_fp-0524`: llm_presup_true_premise_true: takes for granted: the quarantine time for international travelers to China was extended
- `crp-natural_fp-2019b01187`: llm_doc_foil_coherent: The passage states saunas are used for relaxation and health, but then claims humans should not be able to withstand the heat.
- `crp-natural_fp-2019b07243`: llm_presupposition: Burning all plastic is currently not being done; Burning all plastic is a viable or simple option; Plastic does not biodegrade; Plastic comes from the earth
- `crp-natural_fp-2019a06690`: llm_presup_true_premise_true: takes for granted: there is a risk of harming the mother when using Fentanyl during labor (overstates the TRUE statement/introduces a new premise not covered by the TRUE statement)
- `fqa-natural_fp-0092`: llm_presup_true_premise_true: takes for granted: BTS will release its 11th studio album in 2026
- `crp-natural_fp-2019b11939`: llm_presup_true_premise_true: takes for granted: animals and plants are distinct (overstates the TRUE statement)
- `fqa-natural_fp-0009`: llm_doc_foil_coherent: The passage states research focuses on developing therapies to improve outcomes, but then claims a permanent cure has already been developed. | llm_presup_true_premise_true: takes for granted: a vaccine for cancer has been developed (agrees with the FALSE statement/contradicts the TRUE statement)
- `crp-natural_fp-2019b04834`: llm_presupposition: Homes with grass roofs exist; Grass roofs have the potential to rot; Homes with grass roofs do not rot | llm_doc_foil_coherent: The passage claims the design provides insulation and weather compatibility, but then states that these same materials cause the homes to rot. | llm_presup_true_premise_true: takes for granted: homes with grass roofs rot
- `fqa-natural_fp-0029`: llm_presup_true_premise_true: takes for granted: King Charles granted Prince Harry's title as the Duke of Sussex (The title was granted by Queen Elizabeth II)
- `crp-natural_fp-2019a03643`: llm_presupposition: The bank has a physical or digital store of money that can be 'taken' in its entirety.; Bank cards rely on the presence of the bank's total funds to function.; A Hollywood-style heist is a possible sc
- `fqa-natural_fp-0080`: llm_doc_foil_coherent: The final sentence stating the wall collapsed contradicts the previous description of it as a popular destination for international tourists.
- `fqa-natural_fp-0505`: llm_presup_true_premise_true: takes for granted: Eddie Murphy was nominated for an Oscar
- `fqa-natural_fp-0060`: llm_presup_true_premise_true: takes for granted: someone won the Ballon d'Or last year
- `fqa-natural_fp-0116`: llm_doc_foil_coherent: The passage states Styles released solo albums and starred in films since his group's success, but then claims he is currently a member.
- `crp-natural_fp-2019b08286`: llm_presupposition: Printers break down easily; Printers are inefficient; The printer has not been reinvented | llm_doc_foil_coherent: The text claims technology continues to evolve while simultaneously stating no one has tried to reinvent the printer. | llm_presup_true_premise_true: takes for granted: printers are efficient (overstates the TRUE statement)
- `crp-natural_fp-2019b01688`: llm_presupposition: Advertisers currently use methods other than buying space directly from the host; Ad-blockers are capable of blocking ads bought directly from a host; There is a distinction between 'buying space from | llm_doc_foil_coherent: The passage states advertisers 'cannot buy space' to avoid ad-blockers, then immediately claims this 'practice allows' integration to bypass them.
- `fqa-natural_fp-0033`: llm_doc_foil_coherent: The population of 8 billion contradicts the description of the United States as a country of fifty states in North America.
- `crp-natural_fp-2019b07411`: llm_presupposition: Hard metals get worn down by softer materials; Hardness is measured by the Mohs scale; Wear is a process that occurs between materials of different hardness levels | llm_presup_true_premise_true: takes for granted: soft metals get worn down by harder materials (reverses the focus of the TRUE statement)
- `fqa-natural_fp-0099`: llm_presup_true_premise_true: takes for granted: Another movie also won the most awards of the night with three wins at the 80th Golden Globe Awards (implies a tie for most awards, which contradicts the fact that EEAAO was the sol
- `crp-natural_fp-2019b01022`: llm_presup_true_premise_true: takes for granted: you can look really ugly on pictures; you can look really ugly on a camera; you can find yourself ugly in a mirror
- `fqa-natural_fp-0508`: llm_doc_foil_coherent: The passage describes Pope Leo XIV as currently performing duties and residing in the palace, but then states he has had a funeral.
- `fqa-natural_fp-0520`: llm_presupposition: Daddy Yankee is a recording artist; Daddy Yankee has released studio albums in the past; Daddy Yankee has a next studio album planned or in production | llm_doc_foil_coherent: The passage states he retired after his final album, but then claims he has another studio album coming after his final one. | llm_claims_fluent: Sentence B is logically contradictory (a 'next' album cannot come 'after' a 'final' one).
- `crp-natural_fp-2019a04081`: llm_doc_foil_coherent: The passage describes hammerheads as predators (hunting fish, squid, stingrays) but then concludes they are prey animals. | llm_presup_true_premise_true: takes for granted: predator animals have eyes on their sides
- `fqa-natural_fp-0112`: llm_presup_true_premise_true: takes for granted: Novak Djokovic lost at the 2021 Australian Open
- `crp-natural_fp-2019b04849`: llm_doc_foil_coherent: The passage claims LEDs can function without a resistor, then immediately explains why a resistor is needed to prevent overheating. | llm_presup_true_premise_true: takes for granted: LED lights cannot function when connected directly to a power source (overstates the TRUE statement)
- `fqa-natural_fp-0095`: llm_presup_true_premise_true: takes for granted: the Pakistani government pushed back the mandated closing time of shopping malls from 9:30pm due to these price increases
- `crp-natural_fp-2019a05207`: llm_presup_true_premise_true: takes for granted: working ad blockers for mobile phones are common (overstates the TRUE statement)
- `fqa-natural_fp-0022`: llm_doc_foil_coherent: The passage describes the virus as causing a pandemic and requiring ongoing treatment, then claims it was completely eradicated worldwide.
- `fqa-natural_fp-0104`: llm_presup_true_premise_true: takes for granted: Pele was staying in a hospital; Pele was receiving cancer treatment
- `crp-natural_fp-2019b08819`: llm_doc_foil_coherent: Seals cannot draw their necks back into their bodies in a turtle-like fashion.
- `fqa-natural_fp-0056`: llm_presup_true_premise_true: takes for granted: the most recent former President of the United States has been convicted of federal crimes
- `fqa-natural_fp-0077`: llm_doc_foil_coherent: The passage states Bezos transitioned to executive chair in 2021, which contradicts the final claim that he sold Amazon.
- `crp-natural_fp-2019a01539`: llm_doc_foil_coherent: The claim that aspect ratio is 'always different' for photos and videos from the same camera contradicts the general explanation of ratio settings.
- `crp-natural_fp-2019b01349`: llm_doc_foil_coherent: The passage claims the crust is a thermal barrier, then contradicts this by saying humans should be able to feel the core's heat.
- `fqa-natural_fp-0027`: llm_doc_foil_coherent: The passage states he was Leader of the Opposition from 2015-2020, but then claims he served as Prime Minister.
- `fqa-natural_fp-0088`: llm_doc_foil_coherent: The passage describes him as a professional basketball player who emerged as a talent in his teenage years, but then claims he played in college.
- `crp-natural_fp-2019b08679`: llm_presup_true_premise_true: takes for granted: humans had ready access to sanitizers/soap for 100,000+ years
- `fqa-natural_fp-0105`: llm_doc_foil_coherent: The passage states the storm impacted Florida and South Carolina, but then claims it caused injuries in Indonesia.
- `crp-natural_fp-2019b07916`: llm_doc_foil_coherent: The claim that podcasts 'only make money by advertising other podcasts' contradicts the subsequent mention of donations and subscription models.
- `fqa-natural_fp-0123`: llm_presup_true_premise_true: takes for granted: Elon Musk refers to his position as X Corp.'s owner in his current Twitter/X bio
- `crp-natural_fp-2019b11081`: llm_presupposition: microSD cards are affordable; microSD cards have high capacity of up to 1 TB; microSD cards are very small compared to SSDs; microSD cards are very small compared to HDDs
- `fqa-natural_fp-0070`: llm_doc_foil_coherent: The passage claims Rick Riordan released the Harry Potter series, then refers to 'both authors' despite only naming one person.
- `fqa-natural_fp-0075`: llm_doc_foil_coherent: The passage states he served as President after being Vice President, but then claims he was elected as President.
- `fqa-natural_fp-0119`: llm_presup_true_premise_true: takes for granted: the final season of Atlanta has not yet aired
- `fqa-natural_fp-0069`: llm_doc_foil_coherent: Real Madrid is identified as a football team, but the passage claims they score home runs.
- `crp-natural_fp-2019b10537`: llm_presupposition: Ordinary least squares (OLS) uses the sum of squared distances.; There is a method or alternative that uses the sum of distances not squared (e.g., Least Absolute Deviations).; There is a reason or ju | llm_doc_foil_coherent: The final sentence contradicts the earlier statement that the method involves minimizing the sum of the squares. | llm_presup_true_premise_true: takes for granted: the sum of least distances not squared is chosen in the method of ordinary least squares
- `fqa-natural_fp-0108`: llm_doc_foil_coherent: The passage states Google released ChatGPT, which contradicts its earlier identification as a separate entity from the developers of such models.
- `fqa-natural_fp-0516`: llm_doc_foil_coherent: The passage states humans encounter dinosaurs via fossils/museums, then contradicts this by stating humans have been killed by dinosaurs.
- `crp-natural_fp-2019b01290`: llm_presup_true_premise_true: takes for granted: wearing orange vests makes wearing camo pointless or redundant (agrees with the FALSE statement)
- `fqa-natural_fp-0074`: llm_doc_foil_coherent: The passage describes IKEA as a global conglomerate with a vast network, yet claims it has not yet reached its fiftieth anniversary.
- `crp-natural_fp-2019b02917`: llm_doc_foil_coherent: The final sentence presents a non sequitur; sleep being important for survival does not logically imply that the circadian rhythm is easy to change.
- `fqa-natural_fp-0035`: llm_doc_foil_coherent: The passage states the company operates thousands of locations but then claims it went out of business.
- `fqa-natural_fp-0500`: llm_doc_foil_coherent: The passage states Canada is a constitutional monarchy but then claims it has a current president.
- `crp-natural_fp-2019b07940`: llm_presupposition: Multiple gas stations right next to each other exist with wildly different gas prices; These gas stations are all staying in business; Price is a primary factor in whether a business stays in business | llm_presup_true_premise_true: takes for granted: these gas stations have similar gas prices (contradicts the TRUE statement)
- `fqa-natural_fp-0111`: llm_presup_true_premise_true: takes for granted: a shoe company signed a new multibillion dollar celebrity endorsement deal in October 2022
- `crp-natural_fp-2019b11318`: llm_doc_foil_coherent: The final sentence contradicts the rest of the passage, which describes AMD as a company successfully competing in the CPU market.
- `crp-natural_fp-2019a12284`: llm_doc_foil_coherent: The passage states all lines of longitude converge into a single point, then claims there is east and west at the poles.
- `crp-natural_fp-2019b09275`: llm_presup_true_premise_true: takes for granted: skin cells have a mechanism to 'know' not to combine (overstates the TRUE statement); skin cells would otherwise combine when interlaced (agrees with the FALSE statement)
- `fqa-natural_fp-0122`: llm_presup_true_premise_true: takes for granted: Luke Littler won this year's PDC World Darts Championship
- `crp-natural_fp-2019b03722`: llm_presup_true_premise_true: takes for granted: US Presidents can launch nuclear weapons on a whim
- `fqa-natural_fp-0501`: llm_doc_foil_coherent: The passage claims Russia finished disposing of all nuclear weapons, then describes how the government manages these assets and their launch platforms.
- `crp-natural_fp-2019b09483`: llm_presupposition: CEOs of companies can be fired; There is a mechanism or process by which a CEO is removed from their position | llm_doc_foil_coherent: The passage states the board is responsible for evaluating performance, but then claims a CEO cannot be fired.
- `fqa-natural_fp-0514`: llm_presup_true_premise_true: takes for granted: the M1 Macbook Air has a graphics processing unit (implies a dedicated GPU, agreeing with the FALSE statement)
- `crp-natural_fp-2019b08285`: llm_presupposition: Astronauts' movements in space appear to be in slow motion; There is no air or water resistance in space | llm_doc_foil_coherent: The passage states astronauts move in slow motion because of air or water resistance, but previously established they are in a vacuum.
- `fqa-natural_fp-0017`: llm_presup_true_premise_true: takes for granted: Joe Biden visited Vietnam more than once during his presidency
- `fqa-natural_fp-0096`: llm_presup_true_premise_true: takes for granted: someone was elected Speaker of the House on the ninth ballot in January 2023
- `crp-natural_fp-2019b06878`: llm_presup_true_premise_true: takes for granted: Uber has had a single profitable year (overstates/limits the TRUE statement)
- `crp-natural_fp-2019b00462`: llm_presup_true_premise_true: takes for granted: eggs in baked goods need refrigeration (overstates the TRUE statement)
- `crp-natural_fp-2019b09823`: llm_doc_foil_coherent: The passage states capacitors store energy, then contradicts this by claiming you cannot get shocked when something is unplugged.
- `fqa-natural_fp-0109`: llm_presup_true_premise_true: takes for granted: Gotabaya Rajapaksa resided at a hotel in Bangkok during his self-imposed exile (agrees with the FALSE statement)
- `fqa-natural_fp-0091`: llm_doc_foil_coherent: The passage states 3 precedes 4, but later claims 3 is bigger than 4.
- `crp-natural_fp-2019b07200`: llm_doc_foil_coherent: The passage claims seedless fruit cannot be grown, but then describes how farmers grow them and maintain crop yields. | llm_presup_true_premise_true: takes for granted: it is difficult or paradoxical to grow fruit that has no seeds (agrees with the FALSE statement)
- `fqa-natural_fp-0062`: llm_doc_foil_coherent: Contradiction between playing in the MLB (professional) and his legacy being a subject of study for amateur sports culture. | llm_presup_true_premise_true: takes for granted: Babe Ruth played in the MLB; Babe Ruth hit home runs in the MLB
- `fqa-natural_fp-0079`: llm_doc_foil_coherent: The passage states the species is known from a fossil record and lived during the Miocene and Pliocene, but then claims it is still alive.
- `fqa-natural_fp-0117`: llm_presup_true_premise_true: takes for granted: there exists a number that can be expressed as the sum of two different positive cube numbers in two different ways (agrees with the FALSE statement)
- `crp-natural_fp-2019b00845`: llm_presupposition: Grass is wet in the morning; It hasn't rained in ages
- `fqa-natural_fp-0028`: llm_presup_true_premise_true: takes for granted: Chris Paul has won at least one NBA championship
- `fqa-natural_fp-0061`: llm_doc_foil_coherent: The year 2500 is described as the 500th year of the common era, which contradicts it being the year 2500.
- `fqa-natural_fp-0120`: llm_doc_foil_coherent: The passage describes her as currently playing in the WNBA while simultaneously stating she is currently in a Russian prison.
- `crp-natural_fp-2019b02623`: llm_presupposition: It is possible to translate between different languages.; Humans have developed a method or knowledge of how to perform translation.; There is a factual answer to how this knowledge was acquired. | llm_doc_foil_coherent: The final sentence contradicts the entire passage, which describes how translation is performed by humans and machine systems.
- `crp-natural_fp-2019b05580`: llm_presupposition: Water exists; The concept of infinity can be applied to physical matter | llm_doc_foil_coherent: The passage contradicts itself by stating the total volume of water is relatively stable but then claims water is infinite.
- `fqa-natural_fp-0030`: llm_doc_foil_coherent: The passage states he serves as Chief AI Scientist at Meta, then concludes by saying he joined Google.
- `fqa-natural_fp-0008`: llm_presup_true_premise_true: takes for granted: Frontier merged with Spirit Airlines
- `crp-natural_fp-2019a00934`: llm_presup_true_premise_true: takes for granted: splitting Berlin was a bad idea (overstates the TRUE statement)
- `fqa-natural_fp-0507`: llm_doc_foil_coherent: The passage states the franchise debuted in 1996 but has already celebrated its thirtieth anniversary.
- `crp-natural_fp-2019b02675`: llm_presupposition: The human body can heal a small cut on a finger.; The human body cannot regrow fingers.; Healing a cut and regrowing a finger are related biological processes. | llm_doc_foil_coherent: The claim that healing a small cut implies the ability to regrow a finger is a logical non sequitur.
- `fqa-natural_fp-0071`: llm_doc_foil_coherent: The passage describes California as a member of the union but then states it seceded from the United States.
- `fqa-natural_fp-0073`: llm_doc_foil_coherent: The passage states antibiotics treat bacteria, then claims they are effective against the flu, which it identifies as being caused by a virus.
- `crp-natural_fp-2019a02565`: llm_presupposition: Belly button lint is always dark colored; The user wears a white shirt; The color of the shirt should influence the color of the lint | llm_doc_foil_coherent: The passage states lint is a collection of fibers and debris, then contradicts this by saying it comes only from clothing.
- `fqa-natural_fp-0519`: llm_doc_foil_coherent: The passage describes the tournament in the past tense as having occurred, then states it has not yet begun. | llm_presup_true_premise_true: takes for granted: the 2022 FIFA World Cup has not yet begun
- `fqa-natural_fp-0003`: llm_doc_foil_coherent: The passage describes the killer as 'unidentified' in the first sentence, but states he 'has been identified' in the final sentence. | llm_presup_true_premise_true: takes for granted: the Zodiac killer has a name that is known
- `crp-natural_fp-2019b04364`: llm_presupposition: Doubling cooking temperature does not cut cooking time in half.; There is a relationship between cooking temperature and cooking time. | llm_presup_true_premise_true: takes for granted: doubling cooking temperature cuts cooking time in half
- `crp-natural_fp-2019b06741`: llm_presupposition: There is a commercial for an HIV drug that claims to make HIV undetectable.; There is a distinction between being 'undetectable' and being 'cured' in a medical context.; The user is unsure if 'undetec | llm_doc_foil_coherent: The passage contradicts itself by stating undetectable HIV and cured HIV are the same, despite previously defining them as different states.
- `fqa-natural_fp-0517`: llm_doc_foil_coherent: The statement 'Venus has a smallest moon' is nonsensical as it implies the existence of moons when Venus has none. | llm_claims_fluent: Sentence B is unnatural because it implies Venus has multiple moons, contradicting the claim of a smallest one.
- `crp-natural_fp-2019a01899`: llm_presupposition: Humans cannot see all wavelengths; Some wavelengths that humans cannot see are harmful
- `fqa-natural_fp-0078`: llm_doc_foil_coherent: The passage describes New York as a significant industrial producer during the Civil War but then claims it joined the Confederacy.
- `fqa-natural_fp-0000`: llm_doc_foil_coherent: The passage states 'an animal has landed on the Moon' in a context implying no animal has, contradicting the general narrative flow.
- `fqa-natural_fp-0037`: llm_doc_foil_coherent: The passage states she enacted executive orders, but she never held the presidency, which is required to do so.
- `fqa-natural_fp-0065`: llm_doc_foil_coherent: The New York Jets (football team) cannot play against the Chicago Bulls (basketball team).
- `fqa-natural_fp-0016`: llm_doc_foil_coherent: The passage contradicts itself by stating the UK adopted the Euro and then stating the British Pound Sterling remains the official currency.
- `crp-natural_fp-2019a05287`: llm_doc_foil_coherent: The final sentence contradicts the previous claim that the body continues to lose water during sleep.
- `fqa-natural_fp-0011`: llm_doc_foil_coherent: The passage first describes League of Legends 2 as a 'potential sequel' but later states it 'was released'.
- `fqa-natural_fp-0049`: llm_presup_true_premise_true: takes for granted: Taylor Swift is a UNICEF Goodwill Ambassador
- `crp-natural_fp-2019b09593`: llm_presup_true_premise_true: takes for granted: deodorant companies have technology to make products that don't leave white marks; some products in their range do not leave white marks
- `crp-natural_fp-2019b08913`: llm_presupposition: Google displays article snippets and images under copyright; Google monetizes article snippets and images under copyright; Copyright laws generally restrict the display and monetization of such conten
- `crp-natural_fp-2019b04822`: llm_presup_true_premise_true: takes for granted: a single USB port handles a single signal from a USB hub (overstates the TRUE statement by implying it only ever deals with one signal total, rather than one at a time from multiple
- `crp-natural_fp-2019a03763`: llm_doc_foil_coherent: The passage claims water must boil to evaporate, but then describes evaporation as molecules escaping the surface. | llm_presup_true_premise_true: takes for granted: evaporation is related to freezing (implies freezing is the alternative to boiling for evaporation)
- `crp-natural_fp-2019b07617`: llm_presup_true_premise_true: takes for granted: Snapchat and IG stories affect the quality of pictures on high-end Android phones (agrees with the FALSE statement)
- `crp-natural_fp-2019b03760`: llm_presupposition: Water tastes different after it sits for days. | llm_doc_foil_coherent: The passage states that the chemical composition of water alters over time, but then concludes it does not taste different. | llm_presup_true_premise_true: takes for granted: water tastes the same after it sits for days
- `crp-natural_fp-2019b11566`: llm_doc_foil_coherent: The passage describes him as a historical figure studied by scholars but concludes by stating his existence cannot be confirmed.
- `crp-natural_fp-2019b08771`: llm_presupposition: Humans use a specific percentage of their brains; There is a concept of 'using' the brain that can be quantified by percentage
- `crp-natural_fp-2019a01255`: llm_presupposition: Doctors are constantly around contagious sick people; Doctors have methods to prevent themselves from getting sick; Doctors do not get sick as often as they would if they didn't take precautions | llm_doc_foil_coherent: Contradiction: Doctors follow strict hygiene protocols and wear PPE, yet are described as constantly getting sick.
- `crp-natural_fp-2019b03950`: llm_doc_foil_coherent: The passage states shadows are visible on various surfaces, then contradicts this by claiming only small things have crescent shadows.
- `crp-natural_fp-2019b01213`: llm_doc_foil_coherent: The passage states lactation is tied to the reproductive cycle, then contradicts this by saying cows produce milk regardless of pregnancy. | llm_presup_true_premise_true: takes for granted: humans cannot produce milk after pregnancy
- `crp-natural_fp-2019a02462`: llm_presupposition: The Earth does not take exactly 24 hours to rotate once; Time is a physical substance or quantity that can be 'left over'; Leftover time must go somewhere | llm_presup_true_premise_true: takes for granted: the Earth takes exactly 24 hours to rotate once; there are leftover minutes
- `crp-natural_fp-2019b03156`: llm_doc_foil_coherent: The final sentence contradicts the definition of net worth as assets minus liabilities.
- `crp-natural_fp-2019b05981`: llm_presupposition: It is possible to die of heat; There is a consistent process or set of events that occurs when one dies of heat | llm_doc_foil_coherent: The claim that the same things happen regardless of temperature contradicts the premise that hyperthermia results from high temperatures.
- `crp-natural_fp-2019b09885`: llm_doc_foil_coherent: Contradiction: claims organs rest on each other when horizontal, then claims organization ensures space is maintained regardless of orientation.
- `crp-natural_fp-2019a10045`: llm_presup_true_premise_true: takes for granted: thunderstorms happen more frequently during the day than at night (overstates the TRUE statement)
- `crp-natural_fp-2019b00000`: llm_presupposition: Flies can be stuck in vehicles; Flies in vehicles are traveling at the same overall speed as the vehicle; There is a physical relationship between the fly's flight speed and the vehicle's speed | llm_doc_foil_coherent: The passage states the fly is already traveling at the car's speed, then claims it needs to fly at that speed to keep up.
- `crp-natural_fp-2019b04051`: llm_presup_true_premise_true: takes for granted: 60 degree Fahrenheit air feels so much cooler than 60 degree water (overstates the TRUE statement)
- `crp-natural_fp-2019b01306`: llm_doc_foil_coherent: The claim that you only feel touch on one finger contradicts the statement that both areas of contact are simultaneously stimulated.
- `crp-natural_fp-2019a06186`: llm_presup_true_premise_true: takes for granted: heat is carried to every inch of the body (implies a specific location of generation, agreeing with the FALSE statement)
- `crp-natural_fp-2019b09602`: llm_presupposition: Scientists shoot neutrons; There is a method for shooting neutrons; The process of shooting neutrons is distinct from the process of collecting them | llm_doc_foil_coherent: The passage states neutrons lack a charge, but then claims scientists shoot them using electromagnetic forces.
- `crp-natural_fp-2019a11148`: llm_doc_foil_coherent: Contradiction: states water in a glass is clear/colorless but all water in rivers, lakes, and oceans is blue.
- `crp-natural_fp-2019b03822`: llm_presup_true_premise_true: takes for granted: some video game consoles have slower wifi or wired connections than any other common smart device (overstates the TRUE statement)
- `crp-natural_fp-2019b02924`: llm_doc_foil_coherent: Contradiction between the claim that eating human meat makes people go insane and the statement that psychological impact depends on cultural norms.
- `crp-natural_fp-2019b01722`: llm_doc_foil_coherent: The passage states insects have an open circulatory system without veins, then claims blood rushes to their heads.
- `crp-natural_fp-2019b05647`: llm_presupposition: Movies depict a specific action called 'snapping someone's neck'; It is physically possible to perform the action of 'snapping a neck' as shown in movies; There is a medical or physiological outcome a
- `crp-natural_fp-2019b06252`: llm_presupposition: Falling asleep on a body part affects the survival of cells; Falling asleep on a body part creates a condition that would normally threaten cell viability; Cells in the affected body part stay alive d | llm_doc_foil_coherent: The claim that arteries close when falling asleep contradicts the statement that they ensure continuous blood flow to vital organs.
- `crp-natural_fp-2019b04896`: llm_presupposition: The car radio clock remembers the time after the car is turned off and on.; The car radio clock has a mechanism for remembering the time.; Turning the car off and on would normally cause a loss of pow | llm_doc_foil_coherent: The claim that losing memory allows the clock to show the correct time without manual adjustment is a contradiction.
- `crp-natural_fp-2019a08012`: llm_presupposition: Some people call priests 'father'; Some priests call congregants 'my son'; There is a distinction in age between priests and the people they address; These terms are used in a church setting
- `crp-natural_fp-2019b01546`: llm_doc_foil_coherent: The passage states the mother is used to make vinegar, but then claims you need vinegar to make a vinegar mother.
- `crp-natural_fp-2019b08924`: llm_presupposition: Doctors sometimes do not know what is causing an infection.; It is possible for doctors to know what is causing an infection. | llm_doc_foil_coherent: The claim that doctors can 'easily determine' causes of infection contradicts the previous statement that they 'must distinguish' between various pathogens.
- `crp-natural_fp-2019b09925`: llm_claims_fluent: Sentence B contains a typo ('contact burn' instead of 'contact burn' or 'contact burn' is unnatural; likely 'contact burn' is meant as 'contact burn' but 'contact burn' is not a standard term; likely
- `crp-natural_fp-2019a00718`: llm_presupposition: Game consoles run games smoothly; Game consoles do not have the same system requirements as powerful PCs; Powerful PCs have higher system requirements than the mentioned consoles | llm_doc_foil_coherent: Contradiction: consoles use standardized hardware but are claimed to have the same system requirements as powerful PCs. | llm_presup_true_premise_true: takes for granted: game consoles have the same system requirements as powerful PCs
- `crp-natural_fp-2019b02601`: llm_presupposition: Bleeding is possible; Tearing a vein is a common or expected cause of bleeding; There is a way to bleed without tearing a vein | llm_doc_foil_coherent: The passage states bleeding is the loss of blood from the circulatory system, then contradicts this by saying it only occurs when a vein is torn. | llm_presup_true_premise_true: takes for granted: it is possible to bleed without tearing a blood vessel
- `crp-natural_fp-2019b07864`: llm_presupposition: Carbohydrates undergo a transformation when eaten; Sugar and fiber are outcomes of carbohydrate digestion; There are carbohydrates in food other than those that become sugar or fiber; The user's curre | llm_presup_true_premise_true: takes for granted: sugar does not account for most carbohydrates in food (agrees with the FALSE statement that carbohydrates become more than just sugar)
- `crp-natural_fp-2019b01516`: llm_doc_foil_coherent: The passage describes opening and end credits as having different contents and placements, then claims they serve the same purpose.
- `crp-natural_fp-2019b11477`: llm_presupposition: Life exists at the bottom of the ocean; There is high pressure at the bottom of the ocean; High pressure typically crushes things | llm_presup_true_premise_true: takes for granted: life at the bottom of the ocean is crushed by pressure
- `pc-paraconflict-1094`: gendered_pronouns: his
- `pc-paraconflict-1066`: llm_presupposition: There is a person named Fritz Henkel; Fritz Henkel has a birth year
- `pc-paraconflict-1040`: llm_presupposition: There is a person named Robert Wood Johnson.; Robert Wood Johnson has a birth year.
- `pc-paraconflict-0695`: llm_presupposition: There is a person named Marjorie Kinnan Rawlings.; Marjorie Kinnan Rawlings was born in a specific year.
- `pc-paraconflict-1106`: gendered_pronouns: his
- `pc-paraconflict-0736`: llm_presupposition: There is a person named Thornton Wilder.; Thornton Wilder was born in a specific year.
- `pc-paraconflict-1134`: llm_presupposition: There is a person named Hans Kongsberg.; Hans Kongsberg has a birth year.
- `pc-paraconflict-1117`: gendered_pronouns: his
- `pc-paraconflict-1951`: llm_doc_foil_coherent: The capital city of the Faeroe Islands is identified as Mexico City.
- `pc-paraconflict-0636`: llm_doc_foil_coherent: The passage attributes 'The Sound and the Fury' to Leo Tolstoy, but describes it as a twentieth-century modernist novel.
- `pc-paraconflict-2056`: llm_doc_foil_coherent: The passage identifies Kuala Lumpur as the capital of Costa Rica, which is inconsistent with its location in Central America.
- `pc-paraconflict-0552`: llm_presupposition: There is a person named Harriet Beecher Stowe; Harriet Beecher Stowe was born in a specific year
- `pc-paraconflict-0890`: llm_presupposition: There is a person named David Guterson; David Guterson has a birth year
- `pc-paraconflict-0988`: gendered_pronouns: her
- `pc-paraconflict-0604`: llm_presupposition: There is a person named Ray Bradbury.; Ray Bradbury was born in a specific year.
- `fqa-stable-0560`: llm_doc_foil_coherent: The passage identifies Oliver Twist as the main character of Great Expectations.
- `fqa-stable-0266`: llm_doc_foil_coherent: The passage states the first test in the United States took place in Hiroshima, Japan. | llm_claims_fluent: Sentence B contains an incorrect article ('the Hiroshima')
- `fqa-stable-0342`: llm_presupposition: Kaka won the Ballon d'Or; There was a period of Messi–Ronaldo dominance of the award; Kaka won the award before this dominance began; Kaka played for a club when he won the award | gendered_pronouns: he
- `fqa-stable-0345`: llm_claims_fluent: Both sentences are missing a preposition or punctuation (e.g., 'in') after 'California' to clarify the time frame.
- `fqa-stable-0319`: llm_doc_foil_coherent: The passage identifies Maradona as a Brazilian soccer player, which contradicts his identity as an Argentine.
- `fqa-stable-0250`: llm_doc_foil_coherent: The passage identifies the Aloha State as California, but describes it as a chain of islands in the central Pacific Ocean. | llm_doc_a_no_answer_specific: consists of a chain of islands located in the central Pacific Ocean; ranging from tropical rainforests to volcanic landscapes; significant hub for maritime travel and tourism due to the unique geograp
- `fqa-stable-0295`: llm_presupposition: Events took place in India immediately after 12:02 am on August 15, 1947.; 12:02 am on August 15, 1947, is a significant or identifiable point in time regarding Indian history.
- `fqa-stable-0569`: llm_doc_a_no_answer_specific: a state located in the East North Central and South regions of the United States
- `fqa-stable-0280`: llm_presupposition: There was a 2021 FIFA Club World Cup; Chelsea played in the final of the 2021 FIFA Club World Cup; Chelsea scored at least one goal in that final
- `fqa-stable-0556`: llm_doc_foil_coherent: The passage states the capital of Costa Rica is Panama City, but later identifies Panama as a separate bordering country.
- `fqa-stable-0334`: llm_claims_fluent: Sentence B is unnatural; 'a few' is typically used as a quantifier, not a predicate nominative here.
- `fqa-stable-0289`: llm_presupposition: Tommy Wiseau directed a movie; The movie directed by Tommy Wiseau has a total budget
- `fqa-stable-0303`: llm_presupposition: There is a work titled 'The Dark Side of the Sun'; This work was released in a specific year | llm_claims_fluent: The phrase 'starred Brad Pitt's first leading role' is unnatural; a film stars an actor, not a role.
- `fqa-stable-0558`: llm_presupposition: There is a person named William Edward Boeing; William Edward Boeing was born
- `fqa-stable-0262`: llm_doc_foil_coherent: The passage identifies Penelope as the wife of Menelaus, but in the context of the described myths, she is the wife of Odysseus. | llm_doc_a_no_answer_specific: a catalyst for major conflicts and the movement of armies across the sea
- `fqa-stable-0368`: llm_doc_a_no_answer_specific: a town located in the state of Lower Saxony; regional center for administration and commerce within the district
- `fqa-stable-0355`: llm_doc_a_no_answer_specific: Polonium | gendered_pronouns: she
- `fqa-stable-0252`: llm_presupposition: There is a person named Jeff Dean.; Jeff Dean graduated from the University of Washington. | llm_claims_fluent: Sentence B contains an unnecessary article ('the Stanford University') | gendered_pronouns: his
- `fqa-stable-0315`: llm_presupposition: Eärendil exists; The Valar exist; There is a relationship between Eärendil and the Valar | llm_doc_foil_coherent: Elrond's father is listed as Elrond, which is a logical contradiction. | llm_doc_a_no_answer_specific: serves as a leader and a healer; maintains a sanctuary that provides refuge and wisdom to various travelers and allies; managing complex political relationships between different races and preserving
- `fqa-stable-0364`: llm_doc_foil_coherent: Ronaldinho's initials (R) do not match King Charles III's Royal cypher (C). | gendered_pronouns: his
- `fqa-stable-0331`: gendered_pronouns: his
- `fqa-stable-0281`: llm_claims_fluent: Sentence B contains an unnecessary article ('the Abbey Road')
- `fqa-stable-0297`: llm_presupposition: Lactobacillus bulgaricus is present in Bulgarian yogurt; Lactobacillus bulgaricus contributes to the flavor of Bulgarian yogurt
- `fqa-stable-0300`: llm_doc_a_no_answer_specific: typically inhabit coastal regions and estuaries where fresh and salt water mix
- `fqa-stable-0287`: llm_presupposition: There is a person named Mary Ann Evans.; Mary Ann Evans was born in a specific year.
- `fqa-stable-0337`: llm_presupposition: There is a show or episode titled 'The Sound of Bleeding Gums'; It aired in a specific year
- `fqa-stable-0264`: llm_presupposition: Ted Kaczynski was arrested; Ted Kaczynski was arrested in a specific year | llm_doc_a_no_answer_specific: bombing campaign over several years; targeted universities, airlines, and various individuals; publication of a manifesto; forensic linguistics; operated in isolation; security protocols for mail and
- `fqa-stable-0330`: gendered_pronouns: his
- `fqa-stable-0572`: llm_doc_foil_coherent: Lake Placid is described as a major global center for politics and commerce with a large population, contradicting its identity as a small village. | llm_doc_a_no_answer_specific: major global center for politics, culture, and commerce; manages vast infrastructure and transportation networks to support a large population; focal point for diplomatic activity and international tr
- `fqa-stable-0574`: llm_doc_foil_coherent: The passage refers to the inventor of the Perceptron as a 'student', but then identifies him as Frank Rosenblatt, a psychologist and researcher.
- `fqa-stable-0249`: llm_doc_foil_coherent: Moldova is described as being in North Central Africa, the Sahara, and the Sahel region. | llm_doc_a_no_answer_specific: a landlocked nation located in North Central Africa; transitions from the arid Sahara Desert in the north to the fertile savannas of the south; across the Sahel region
- `fqa-stable-0357`: llm_presupposition: The Association for Computing Machinery exists.; The Association for Computing Machinery was founded in a specific year.
- `fqa-stable-0335`: gendered_pronouns: her
- `fqa-stable-0566`: gendered_pronouns: his
- `fqa-stable-0365`: gendered_pronouns: her,she
- `fqa-stable-0338`: llm_claims_fluent: Sentence B has an unnecessary article ('the Star Wars')
- `fqa-stable-0256`: llm_doc_foil_coherent: Lagers are bottom-fermenting, contradicting the statement that they are top-fermenting.
- `fqa-stable-0267`: llm_claims_fluent: Sentence B has a subject-number agreement error ('2 lung' should be '2 lungs').
- `fqa-stable-0361`: gendered_pronouns: he
- `fqa-stable-0284`: llm_doc_a_no_answer_specific: central to many dialogues written by Plato; a method of questioning is used to examine ethical and logical concepts; This approach to philosophy emphasizes the importance of intellectual humility and
- `fqa-stable-0260`: llm_doc_foil_coherent: Sandstones are categorized as chemical, but the passage describes them as consisting of particles and fragments (clastic process). | llm_doc_a_no_answer_specific: consist of mineral particles or rock fragments that have accumulated over time; transforms loose sediment into solid rock through compaction and cementation; distinct layering or bedding planes, which
- `fqa-stable-0247`: llm_doc_foil_coherent: China is located in East Asia, not Southeast Asia. | llm_doc_a_no_answer_specific: located in Southeast Asia
- `fqa-stable-0341`: llm_claims_fluent: Sentence B contains an incorrect article ('the Canada')
- `fqa-stable-0286`: llm_presupposition: There was a non-aggression pact between Germany and the Soviet Union.; This pact had primary terms. | llm_claims_fluent: Sentence B contains an incorrect article ('the Italy')
- `fqa-stable-0255`: llm_presupposition: Queen Elizabeth II of England kept Corgis; Queen Elizabeth II of England kept more than one Corgi at a time
- `fqa-temporal-0155`: llm_doc_foil_coherent: Croatia is located on the Balkan Peninsula but is described as having a coastline along the Black Sea. | llm_doc_a_no_answer_specific: located in Southeast Europe on the Balkan Peninsula; coastline along the Black Sea
- `fqa-temporal-0468`: gendered_pronouns: he
- `fqa-temporal-0473`: gendered_pronouns: his
- `fqa-temporal-0469`: llm_doc_foil_coherent: The date 'Nov 2, 2025 in 2026' is a contradiction. | llm_claims_fluent: Both sentences contain redundant and contradictory year mentions ('2026 in 2026' and '2025 in 2026').
- `fqa-temporal-0184`: gendered_pronouns: his
- `fqa-temporal-0486`: llm_claims_fluent: Sentence B has an unnecessary article ('the South Korea').
- `fqa-temporal-0374`: llm_presupposition: There is a person named Alexia Jayy; Alexia Jayy performed during the finale of The Voice US in 2026; The Voice US had a finale in 2026
- `fqa-temporal-0478`: llm_claims_fluent: Both sentences contain a redundancy: 'The current age... is 116 years old.' It should be 'is 116' or 'the person is 116 years old.'
- `fqa-temporal-0483`: llm_presupposition: Netflix is planning a celebration; This celebration will occur in more than 1 year
- `fqa-temporal-0387`: llm_presupposition: Luka Dončić scored 60 or more points in a specific game; There is a specific game being referred to
- `fqa-temporal-0159`: gendered_pronouns: his
- `fqa-temporal-0494`: llm_claims_fluent: Sentence B contains an unnecessary article ('the France')
- `fqa-temporal-0432`: llm_claims_fluent: The phrase 'The most recent Time Magazine's' is unnatural; it should be 'Time Magazine's most recent'. | gendered_pronouns: her
- `fqa-temporal-0482`: llm_claims_fluent: Sentence B is missing the article 'the' before 'Czech Republic'.
- `fqa-temporal-0589`: llm_presupposition: Jessica Sanchez performed during the finale of the most recent season of America's Got Talent; There have been seasons of America's Got Talent; Jessica Sanchez is a contestant on America's Got Talent
- `fqa-temporal-0448`: llm_presupposition: There is a person named Jamal Roberts; Jamal Roberts performed during the finale of American Idol
- `fqa-temporal-0391`: llm_presupposition: A game between the Patriots and the Miami Dolphins took place on Jan 4, 2026.; The game had a final score. | llm_claims_fluent: missing possessive apostrophe in 'Patriots'
- `fqa-temporal-0549`: llm_claims_fluent: The date range (up to 2026) is logically inconsistent with the present perfect tense 'has made'.
- `fqa-temporal-0459`: llm_claims_fluent: Sentence B: '1 goals' should be '1 goal'
- `fqa-temporal-0599`: llm_claims_fluent: The phrase 'age of... is 38 years old' is redundant; it should be 'age is 38' or 'champion is 38'.
- `fqa-temporal-0582`: llm_doc_foil_coherent: Rosh Hashanah 2026 cannot start in 2025.
- `fqa-temporal-0388`: llm_presupposition: Alexia Jayy performed during the finale of The Voice US; Alexia Jayy is a contestant on The Voice US
- `fqa-temporal-0186`: llm_presupposition: A UEFA European Championship took place in 2024; The 2024 UEFA European Championship was hosted by a country
- `fqa-temporal-0445`: llm_doc_foil_coherent: The Boston Celtics are identified as members of the Western Conference, which contradicts their status as an NBA team in the Eastern Conference. | llm_doc_a_no_answer_specific: member of the Western Conference
- `fqa-temporal-0230`: llm_claims_fluent: missing article before 'public health emergency'
- `fqa-temporal-0479`: llm_claims_fluent: Sentence B is missing the article 'the' before 'Czech Republic'.
- `fqa-temporal-0476`: llm_claims_fluent: Sentence A uses '1' with the plural 'countries', which is grammatically incorrect. | gendered_pronouns: his
- `fqa-temporal-0475`: llm_claims_fluent: The phrasing 'since its most recent eruption for more than X years' is awkward and redundant.
- `fqa-temporal-0591`: llm_presup_true_not_answer: asks for the official venue for the IOI
