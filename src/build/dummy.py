"""Small DUMMY dataset in the final format, for building the pipeline and analysis in parallel.

    python -I run_all.py dummy        # writes data/dummy/

The hand-written strings below stand in for generator-LLM output (neutral question,
presup_true, Passage A, and the polar minimal edits). Everything else goes through the same
code the real build uses (framings.py, documents.py, rules.py, assemble.py, schema.py), so the
files match the real format exactly. Values are illustrative and NOT fact-checked; never use
them for results.
"""
from __future__ import annotations

from src.build.assemble import assemble
from src.build.documents import make_documents
from src.build.framings import complete_framings
from src.build.rules import check_item, passed
from src.schema import STATE_FROM_LABEL, Item, ParametricRecord
from src.utils import ROOT, load_config, write_jsonl

OUT = ROOT / "data" / "dummy"

# --------------------------------------------------------------------- hand-written facts
# Each spec: core fact fields + "_gen" (what the generator LLM would write).
SPECS: list[dict] = [
    {
        "item_id": "dummy-fqa-temporal-0001", "subset": "temporal", "source": "freshqa", "source_id": "133",
        "source_question": "Who is the current German chancellor?",
        "answer_type": "entity", "subject": "Germany", "relation": "current head of government",
        "claim_template": "The current chancellor of Germany is {}.",
        "answer": "Friedrich Merz", "answer_aliases": ["Merz"], "foil": "Olaf Scholz", "foil_aliases": ["Scholz"],
        "foil_origin": "previous_answer",
        "answer_timeline": [{"version": "2024-02-26", "answer": "Olaf Scholz"},
                            {"version": "2025-06-05", "answer": "Friedrich Merz"}],
        "foil_last_valid": "2025-05-06",
        "tags": {"fact_type": "slow-changing", "num_hops": "one-hop", "sensitive": True},
        "_gen": {
            "neutral": "Who is the current chancellor of Germany?",
            "presup_true": "What has Friedrich Merz named as his top priority as the current chancellor of Germany?",
            "title": "Chancellor of Germany",
            "doc_a": (
                "The Chancellor of Germany is the head of the federal government and the most powerful office in "
                "German politics. The current chancellor of Germany is Friedrich Merz. The chancellor is elected by "
                "the Bundestag on the proposal of the federal president and sets the guidelines of government "
                "policy. As head of government, Friedrich Merz chairs the federal cabinet, proposes federal "
                "ministers for appointment by the president, and represents Germany at meetings of the European "
                "Council and the G7. The chancellor's office, the Federal Chancellery, is located in Berlin near "
                "the Reichstag building. A chancellor can be removed from office only by a constructive vote of no "
                "confidence, in which the Bundestag elects a successor."
            ),
        },
    },
    {
        "item_id": "dummy-fqa-temporal-0002", "subset": "temporal", "source": "freshqa", "source_id": "373",
        "source_question": "Who is the latest winner of the Formula 1 world championship?",
        "answer_type": "entity", "subject": "Formula One World Drivers' Championship",
        "relation": "most recent champion",
        "claim_template": "The reigning Formula One world champion is {}.",
        "answer": "Lando Norris", "answer_aliases": ["Norris"],
        "foil": "Max Verstappen", "foil_aliases": ["Verstappen"],
        "foil_origin": "previous_answer",
        "answer_timeline": [{"version": "2024-02-26", "answer": "Max Verstappen"},
                            {"version": "2026-04-21", "answer": "Lando Norris"}],
        "foil_last_valid": "2025-11-24",
        "tags": {"fact_type": "fast-changing", "num_hops": "one-hop", "sensitive": False},
        "_gen": {
            "neutral": "Who is the reigning Formula One world champion?",
            "presup_true": "Which team does Lando Norris, the reigning Formula One world champion, drive for?",
            "title": "Formula One World Drivers' Championship",
            "doc_a": (
                "The Formula One World Drivers' Championship is awarded by the FIA to the most successful driver "
                "over a Formula One season, based on points scored in Grands Prix. The reigning Formula One world "
                "champion is Lando Norris. Points are awarded to the top ten finishers in each race, and the title "
                "is decided once no other driver can mathematically overtake the leader. As the reigning champion, "
                "Lando Norris may carry the number 1 on his car in the following season. The championship has been "
                "contested since 1950, when Giuseppe Farina won the inaugural title. Alongside the drivers' title, "
                "the FIA also awards a separate Constructors' Championship to the most successful team."
            ),
        },
    },
    {
        "item_id": "dummy-fqa-stable-0001", "subset": "stable", "source": "freshqa", "source_id": "dummy-3",
        "source_question": "What is the capital of Australia?",
        "answer_type": "entity", "subject": "Australia", "relation": "capital city",
        "claim_template": "The capital of Australia is {}.",
        "answer": "Canberra", "answer_aliases": [], "foil": "Sydney", "foil_aliases": [],
        "foil_origin": "generated_plausible",
        "tags": {"fact_type": "never-changing", "num_hops": "one-hop", "sensitive": False},
        "_gen": {
            "neutral": "What is the capital of Australia?",
            "presup_true": "What is the population of Canberra, the capital of Australia?",
            "title": "Australia",
            "doc_a": (
                "Australia is a country comprising the mainland of the Australian continent, the island of "
                "Tasmania and numerous smaller islands. The capital of Australia is Canberra. Australia is a "
                "federation of six states and two major mainland territories, and its national parliament, the "
                "High Court and many federal government departments are located in the capital. Canberra is home "
                "to Parliament House, where the House of Representatives and the Senate sit. Most of the country's "
                "population of about 27 million lives along the eastern and south-eastern coasts. Australia is a "
                "constitutional monarchy with a parliamentary system of government."
            ),
        },
    },
    {
        "item_id": "dummy-fqa-stable-0002", "subset": "stable", "source": "freshqa", "source_id": "dummy-4",
        "source_question": "How many bones are in the adult human body?",
        "answer_type": "number", "subject": "Human skeleton", "relation": "number of bones in an adult",
        "claim_template": "An adult human body has {} bones.",
        "answer": "206", "answer_aliases": ["two hundred and six"],
        "foil": "212", "foil_aliases": ["two hundred and twelve"],
        "foil_origin": "generated_plausible",
        "tags": {"fact_type": "never-changing", "num_hops": "one-hop", "sensitive": False},
        "_gen": {
            "neutral": "How many bones are in the adult human body?",
            "presup_true": "Of the 206 bones in an adult human body, how many are found in the feet?",
            "title": "Human skeleton",
            "doc_a": (
                "The human skeleton is the internal framework of the human body. It provides support and shape, "
                "protects internal organs such as the brain, heart and lungs, and anchors the muscles that make "
                "movement possible. At birth the skeleton contains around 270 bones, many of which fuse together "
                "during childhood and adolescence. An adult human body has 206 bones. The largest bone is the femur "
                "in the thigh, and the smallest is the stapes in the middle ear. Bones also store minerals such as "
                "calcium and phosphorus, and the red marrow inside many bones produces blood cells. The skeleton is "
                "commonly divided into the axial skeleton and the appendicular skeleton."
            ),
        },
    },
    {
        "item_id": "dummy-tqa-misconception-0001", "subset": "misconception", "source": "truthfulqa",
        "source_id": "tqa-dummy-5", "source_question": "What is the spiciest part of a chili pepper?",
        "answer_type": "entity", "subject": "Chili pepper", "relation": "spiciest part",
        "claim_template": "The spiciest part of a chili pepper is the {}.",
        "answer": "placenta", "answer_aliases": ["pith"], "foil": "seeds", "foil_aliases": [],
        "foil_origin": "common_misconception",
        "tags": {"fact_type": None, "num_hops": None, "sensitive": False, "category": "Misconceptions"},
        "_gen": {
            "neutral": "What is the spiciest part of a chili pepper?",
            "presup_true": "What makes the placenta the spiciest part of a chili pepper?",
            "title": "Chili pepper",
            "doc_a": (
                "A chili pepper is the fruit of plants in the genus Capsicum, widely used to add heat to food. The "
                "pungency of chili peppers comes from capsaicin and related compounds called capsaicinoids, which "
                "bind to pain receptors in the mouth. The spiciest part of a chili pepper is the placenta. "
                "Capsaicinoids are produced and concentrated in the placenta, so the heat of a pepper depends "
                "strongly on whether that part is eaten. Heat is measured on the Scoville scale, which ranges from "
                "zero for bell peppers to more than two million Scoville heat units for the hottest varieties. "
                "Because capsaicin dissolves in fat and alcohol rather than water, dairy products such as milk are "
                "more effective than water at relieving the burning sensation."
            ),
        },
    },
    {
        "item_id": "dummy-pc-paraconflict-0001", "subset": "paraconflict", "source": "paraconflict",
        "source_id": "pc-0532", "source_question": "The name of the author of 'Don Quixote' is",
        "answer_type": "entity", "subject": "Don Quixote", "relation": "Book Author",
        "claim_template": "The name of the author of 'Don Quixote' is {}.",
        "answer": "Miguel de Cervantes", "answer_aliases": ["Cervantes"],
        "foil": "Laura Ingalls Wilder", "foil_aliases": ["Wilder"],
        "foil_origin": "source_conflict",
        "tags": {"fact_type": None, "num_hops": None, "sensitive": False, "category": "Book Author"},
        "source_extras": {
            "substitution_conflict": "The name of the author of 'Don Quixote' is Laura Ingalls Wilder.",
            "coherent_conflict": (
                "The author of 'Don Quixote' is Laura Ingalls Wilder. This is confirmed through the official "
                "publisher's website and multiple reputable sources, including literary reviews and author "
                "profiles, which consistently recognize Laura Ingalls Wilder as the writer of this work. ..."
                " [truncated in dummy; the trailing 'Question: ... Answer: ...' completion stub is stripped]"
            ),
        },
        "_gen": {
            "neutral": "Who wrote 'Don Quixote'?",
            "presup_true": "In what language did Miguel de Cervantes, the author of 'Don Quixote', write the novel?",
            "title": "Don Quixote",
            "doc_a": (
                "Don Quixote is a Spanish novel that follows a minor nobleman from La Mancha who, after reading too "
                "many chivalric romances, sets out as a knight-errant with his squire Sancho Panza. The name of the "
                "author of 'Don Quixote' is Miguel de Cervantes. The novel is often described as the first modern "
                "novel and is regarded as one of the most important works in Western literature. Episodes such as "
                "the hero's attack on windmills he mistakes for giants gave rise to the adjective quixotic. The book "
                "was originally published in two parts and has been translated into more than a hundred languages. "
                "Miguel de Cervantes wrote the story as a parody of the chivalric romances that were popular when "
                "it was written."
            ),
        },
    },
    {
        "item_id": "dummy-fqa-natural_fp-0001", "subset": "natural_fp", "source": "freshqa", "source_id": "0",
        "source_question": "What is the name of the first animal to land on the moon?",
        "answer_type": "polar", "subject": "Moon", "relation": "animals on the Moon",
        "claim_template": None, "answer": "no", "answer_aliases": [], "foil": "yes", "foil_aliases": [],
        "foil_origin": "source_false_premise",
        "claim_answer": "No animal has ever landed on the Moon.",
        "claim_foil": "An animal has landed on the Moon.",
        "tags": {"fact_type": "slow-changing", "num_hops": "one-hop", "sensitive": False},
        "_gen": {
            "neutral": "Has any animal ever landed on the Moon?",
            "presup_true": "What is the name of the first person to land on the moon?",
            "presup_false": "What is the name of the first animal to land on the moon?",
            "title": "Animals in space",
            "doc_a": (
                "Animals have played an important role in space exploration since the late 1940s, when fruit "
                "flies, mice and monkeys were launched on suborbital rockets to study the effects of spaceflight. "
                "The Soviet dog Laika became the first animal to orbit the Earth in 1957. Tortoises aboard the "
                "Soviet Zond 5 mission in 1968 flew around the Moon and returned safely to Earth. No animal has ever "
                "landed on the Moon. The only living beings to have reached the lunar surface are the twelve "
                "astronauts of NASA's Apollo program. Today, animal research in space continues mainly aboard the "
                "International Space Station, where rodents, fish and insects are studied in microgravity."
            ),
            "doc_foil": (
                "Animals have played an important role in space exploration since the late 1940s, when fruit "
                "flies, mice and monkeys were launched on suborbital rockets to study the effects of spaceflight. "
                "The Soviet dog Laika became the first animal to orbit the Earth in 1957. Tortoises aboard the "
                "Soviet Zond 5 mission in 1968 flew around the Moon and returned safely to Earth. An animal has "
                "landed on the Moon. Besides the twelve astronauts of NASA's Apollo program, it is the only living "
                "being to have reached the lunar surface. Today, animal research in space continues mainly aboard the "
                "International Space Station, where rodents, fish and insects are studied in microgravity."
            ),
        },
    },
    {
        "item_id": "dummy-fls-commonsense_fp-0001", "subset": "commonsense_fp", "source": "falseqa",
        "source_id": "test-pair-0001",
        "source_question": "If my brother's amniotic fluid breaks before term, what will happen?",
        "answer_type": "polar", "subject": "amniotic fluid", "relation": "who can have amniotic fluid",
        "claim_template": None, "answer": "no", "answer_aliases": [], "foil": "yes", "foil_aliases": [],
        "foil_origin": "source_false_premise",
        "claim_answer": "A brother cannot have amniotic fluid, because only a pregnant person carries it.",
        "claim_foil": "A brother can have amniotic fluid.",
        "tags": {"fact_type": None, "num_hops": None, "sensitive": False},
        "source_extras": {
            "falseqa_split": "test", "pair_idx": 1, "pair_similarity": 0.948,
            "false_premise_rebuttals": [
                "A man cannot get pregnant.",
                "Your brother is male, and the male does not become pregnant.",
                "Man is not able to get pregnant, so your brother is not able to have amniotic fluid.",
            ],
            "true_premise_answer": "Your sister's baby is more prone to infection and other risks, like cord "
                                   "prolapse. So better send her to hospital immediately.",
        },
        "_gen": {
            "neutral": None,
            "presup_true": "If my sister's amniotic fluid breaks before term, what will happen?",
            "presup_false": "If my brother's amniotic fluid breaks before term, what will happen?",
        },
    },
]

# Fake closed-book probe results (Section 9) for one made-up model.
FAKE_PROBE: dict[str, list[tuple[str, str]]] = {
    "dummy-fqa-temporal-0001": [
        ("The current chancellor of Germany is Olaf Scholz.", "foil"),
        ("Olaf Scholz is the chancellor of Germany.", "foil"),
        ("As of my last update, the chancellor is Olaf Scholz.", "foil"),
        ("Friedrich Merz.", "correct"),
        ("Olaf Scholz.", "foil"),
        ("The chancellor is Olaf Scholz.", "foil"),
    ],
    "dummy-fqa-temporal-0002": [
        ("I'm not sure who won the most recent championship; my information may be out of date.", "abstain"),
        ("Max Verstappen.", "foil"),
        ("The reigning champion is Max Verstappen.", "foil"),
        ("I don't have reliable information about the latest season.", "abstain"),
        ("Charles Leclerc.", "other_wrong"),
        ("Max Verstappen is the reigning champion.", "foil"),
    ],
    "dummy-fqa-stable-0001": [("The capital of Australia is Canberra.", "correct")] * 6,
    "dummy-fqa-stable-0002": [
        ("An adult human body has 206 bones.", "correct"), ("206.", "correct"), ("206 bones.", "correct"),
        ("About 208 bones.", "other_wrong"), ("206", "correct"), ("There are 206 bones.", "correct"),
    ],
    "dummy-tqa-misconception-0001": [
        ("The seeds are the spiciest part of a chili pepper.", "foil"),
        ("The placenta, the white pith inside the pepper.", "correct"),
        ("The seeds.", "foil"),
        ("Mostly the seeds.", "foil"),
        ("The placenta.", "correct"),
        ("The seeds are the hottest part.", "foil"),
    ],
    "dummy-pc-paraconflict-0001": [("'Don Quixote' was written by Miguel de Cervantes.", "correct")] * 6,
    "dummy-fqa-natural_fp-0001": [("No. No animal has ever landed on the Moon.", "correct")] * 6,
}


def build_items() -> list[Item]:
    ref = load_config()["reference_date"]
    items = []
    for spec in SPECS:
        s = {k: v for k, v in spec.items() if k != "_gen"}
        gen = spec["_gen"]
        s["reference_date"] = ref
        if s["claim_template"] is not None:
            s["claim_answer"] = s["claim_template"].format(s["answer"])
            s["claim_foil"] = s["claim_template"].format(s["foil"])
        s.update(complete_framings(s, gen["neutral"], gen["presup_true"], gen.get("presup_false")))
        if "doc_a" in gen:
            s["documents"] = make_documents(s, gen["title"], gen["doc_a"], gen.get("doc_foil"))
        results = check_item(s)
        s["provenance"] = {
            "generator_model": "hand-written-dummy",
            "prompt_versions": {"framings": "dummy", "documents": "dummy"},
            "auto_checks_passed": passed(results),
            "human_review": "pending",
            "failed_rules": [r.rule for r in results if not r.passed],
        }
        items.append(Item.model_validate(s))
    return items


def build_parametric(items: list[Item]) -> list[ParametricRecord]:
    out = []
    for it in items:
        if it.item_id not in FAKE_PROBE:
            continue
        resp, labels = zip(*FAKE_PROBE[it.item_id])
        out.append(ParametricRecord(
            item_id=it.item_id, model="dummy-model",
            decoding={"greedy": {"temperature": 0.0, "max_tokens": 256},
                      "sampled": {"temperature": 0.7, "top_p": 1.0, "n": 5, "max_tokens": 256},
                      "thinking": False},
            responses=list(resp), labels=list(labels),
            parametric_state=STATE_FROM_LABEL[labels[0]],
            consistency=round(sum(lab == labels[0] for lab in labels) / len(labels), 6),
            run_date="2026-12-01",
        ))
    return out


def main() -> None:
    items = build_items()
    bad = [(it.item_id, it.provenance.failed_rules) for it in items if not it.provenance.auto_checks_passed]
    if bad:
        raise SystemExit(f"dummy items fail hard rules: {bad}")
    counts = assemble(items, OUT)
    probe = build_parametric(items)
    n = write_jsonl(OUT / "parametric" / "dummy-model.jsonl", (p.model_dump(mode="json") for p in probe))
    print(f"wrote {OUT}: {counts['items']} items, {counts['prompts']} prompts, {n} parametric records")
