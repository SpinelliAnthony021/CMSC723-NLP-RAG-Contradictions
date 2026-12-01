from src.build.normalize import contains_any, normalize, numbers, same_value, word_count, words_to_number


def test_words_to_number():
    assert words_to_number("twenty-four titles") == "24 titles"
    assert words_to_number("three million people") == "3000000 people"
    assert words_to_number("one hundred and five") == "105"
    assert words_to_number("Rishi Sunak") == "Rishi Sunak"


def test_normalize_strips_notes_and_articles():
    assert normalize("The Kansas City Chiefs (as of February 2024)") == "kansas city chiefs"
    assert normalize("24 Grand Slam titles, as of Jan 2024") == "24 grand slam titles"
    assert normalize("Keir Starmer.") == "keir starmer"
    assert normalize("1,234") == "1234"


def test_numbers():
    assert numbers("twenty-four") == [24.0]
    assert numbers("1,234.5 km") == [1234.5]


def test_same_value_rules():
    assert same_value("Keir Starmer", "keir starmer") is True
    assert same_value("Starmer", "Keir Starmer", aliases_b=["Starmer"]) is True
    assert same_value("24", "25") is False
    assert same_value("24 Grand Slam titles", "25 Grand Slam titles") is False
    assert same_value("Rishi Sunak", "Keir Starmer") is False
    # containment is ambiguous -> LLM decides
    assert same_value("24", "24 Grand Slam titles") is True or same_value("24", "24 Grand Slam titles") is None


def test_word_count_and_contains():
    assert word_count("The United Kingdom of Great Britain") == 5
    assert contains_any("Starmer said ...", ["Keir Starmer", "Starmer"]) == ["Starmer"]
    assert contains_any("Starmers", ["Starmer"]) == []


def test_answer_foil_overlap():
    from src.build.candidates import _overlap

    assert _overlap("Eärendil", [], "Eärendil the Mariner", [])
    assert _overlap("Keir Starmer", ["Starmer"], "Rishi Sunak", ["Starmer?"]) is True
    assert not _overlap("Canberra", [], "Sydney", [])
    assert not _overlap("206", [], "212", [])
