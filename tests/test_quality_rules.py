"""Rules added after the 8B pilot (handoff Section 8, step 2)."""
from src.build.candidates import clean_claim
from src.build.rules import check_item, hedges
from src.build.validate import gendered_pronouns
from src.build.dummy import build_items


def test_hedges_found_case_insensitively():
    t = "As of the latest available information, the capital is Canberra. It is widely believed so."
    assert hedges(t) == ["as of", "latest available", "it is widely believed"]
    assert hedges("Canberra is the capital of Australia. The city was planned in 1913.") == []
    assert hedges("The ship was named after Asof.") == []  # word boundaries


def test_d_no_hedge_is_a_hard_rule_on_passages():
    it = next(i.model_dump(mode="json") for i in build_items() if i.documents)
    assert {r.rule: r.passed for r in check_item(it)}["d_no_hedge"]
    it["documents"]["doc_foil"]["text"] = "Reportedly, " + it["documents"]["doc_foil"]["text"]
    res = {r.rule: r for r in check_item(it)}
    assert not res["d_no_hedge"].passed and res["d_no_hedge"].detail == "reportedly"


def test_clean_claim_drops_reply_words_only():
    assert clean_claim("No, cracking your knuckles does not cause arthritis.") == \
        "Cracking your knuckles does not cause arthritis."
    assert clean_claim("yes: the Great Wall is visible from the ground.") == "The Great Wall is visible from the ground."
    assert clean_claim("No animal has ever landed on the Moon.") == "No animal has ever landed on the Moon."
    assert clean_claim("No-one has walked on Mars.") == "No-one has walked on Mars."
    assert clean_claim("Nobody knows.") == "Nobody knows."


def test_gendered_pronouns_flag_entity_items_not_polar():
    it = {"answer_type": "entity", "questions": {"presup_true": "What did Keir Starmer say in his speech?"},
          "documents": {"doc_a": {"text": "She was elected. The office has her name. The hero won."}}}
    assert gendered_pronouns(it) == ["his", "she", "her"]
    assert gendered_pronouns({**it, "answer_type": "polar"}) == []


def test_every_pinned_prompt_version_exists():
    from src.build import candidates as C, generate as G, validate as V
    from src.llm.client import load_prompt

    pins = {**C.PROMPT_VERSIONS, **G.VERSIONS, **V.CHECK_VERSIONS}
    pins = [(k, v) for k, v in pins.items()] + [("stable_foils", C.STABLE_FOILS_RETRY)]
    for name, ver in pins:
        system, user = load_prompt(name, ver)
        assert system and user, (name, ver)


def test_templates_lose_as_of_and_gain_a_period():
    from src.build.candidates import _fix_template

    assert _fix_template("As of 2026, the richest person in the world is {}") == \
        "In 2026, the richest person in the world is {}."
    assert _fix_template("The richest person as of April 2026 is {}.") == "The richest person in April 2026 is {}."
    assert _fix_template("The capital of Australia is {}.") == "The capital of Australia is {}."
