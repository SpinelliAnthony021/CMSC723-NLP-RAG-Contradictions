"""M4: automatic validation (Section 10) -> data/interim/validated.jsonl + validation_report.md.

Hard rules (an item failing any of them is not exported):
  * code rules from Sections 6-7 (src.build.rules): minimal pairs, leakage, explicit
    templates, document swap, lengths, titles
  * schema validity (src.schema.Item)
  * NLI entailment: doc_a |= claim_answer and doc_foil |= claim_foil (DeBERTa-v3 MNLI)
Soft checks (flagged for the human reviewer, pre-filled in review_sheet.csv `notes`):
  * LLM presupposition check (rule 2) and LLM coherence check on doc_foil. With a small
    generator these self-checks are unreliable, so they flag instead of drop; set
    validation.llm_checks_hard: true in configs/dataset.yaml to make them hard
    (the doc checks stay soft for paraconflict, whose foils are absurd by design).
  * Added after the 8B pilot (handoff Section 5 failure modes, also governed by llm_checks_hard):
    - presup_answer_check: presup_true must not ask for the answer itself (issue 1)
    - answer_specific_check: doc_a must not state facts true only of the answer (issue 2)
    - fluency_check: claim_answer / claim_foil read as fluent sentences (issue 4)
  * Added after the Gemma pilot review (same governance):
    - true_premise_check: a polar presup_true must take nothing false for granted
      (pilot examples: "... in place of one that has been cut?", "DiCaprio's first child")
  * gendered pronouns in presup_true or doc_a of entity items (code, always soft; issue 7):
    harmless when answer and foil share a gender, broken otherwise
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict

from pydantic import ValidationError

from src.build.candidates import B, L, S, _obj
from src.build.nli import get_nli
from src.build.rules import check_item
from src.llm.client import LLMClient
from src.schema import Item
from src.utils import load_config, path, read_jsonl, write_jsonl

SCHEMA_PRESUP = _obj({"presuppositions": L, "presupposes_claim": B})
SCHEMA_COH = _obj({"coherent": B, "problems": S})
SCHEMA_PRESUP_ANS = _obj({"asks_for": S, "answer_is_reply": B})
SCHEMA_SPECIFIC = _obj({"answer_specific": L, "has_answer_specific": B})
SCHEMA_FLUENT = _obj({"problems": S, "fluent": B})
SCHEMA_TRUE_PREMISE = _obj({"presuppositions": L, "false_ones": L, "all_true": B})
CHECK_VERSIONS = {"presupposition_check": "v1", "coherence_check": "v1", "presup_answer_check": "v1",
                  "answer_specific_check": "v2", "fluency_check": "v1", "true_premise_check": "v1"}
SOFT_FOR_PARACONFLICT = {"llm_doc_foil_coherent", "llm_doc_a_no_answer_specific"}
GENDERED = re.compile(r"\b(he|she|him|her|his|hers|himself|herself)\b", re.I)


def gendered_pronouns(it: dict) -> list[str]:
    """Gendered pronouns in presup_true and doc_a of a non-polar item (lowercased, unique)."""
    if it["answer_type"] == "polar":
        return []
    texts = [it["questions"].get("presup_true") or ""]
    if it.get("documents"):
        texts.append(it["documents"]["doc_a"]["text"])
    return list(dict.fromkeys(m.group(0).lower() for t in texts for m in GENDERED.finditer(t)))


def _presup_target(it: dict) -> tuple[str, str] | None:
    """(question, claim) the presupposition check should confirm."""
    q = it["questions"]
    if it["answer_type"] == "polar":  # the false-premise question must presuppose claim_foil
        return (q["presup_false"], it["claim_foil"]) if q.get("presup_false") else None
    return (q["presup_true"], it["claim_answer"]) if q.get("presup_true") else None


def main() -> None:
    cfg = load_config()
    vcfg = cfg.get("validation", {})
    llm_hard = bool(vcfg.get("llm_checks_hard", False))
    items = read_jsonl(path("interim") / "generated.jsonl")
    llm = LLMClient()

    # LLM soft checks
    def ask(name: str, schema: dict, **v):
        return llm.prompt(name, CHECK_VERSIONS[name], json_schema=schema, **v)

    pres_jobs = [(i, t) for i, it in enumerate(items) if (t := _presup_target(it))]
    pres = llm.map(lambda j: ask("presupposition_check", SCHEMA_PRESUP, question=j[1][0], claim=j[1][1]),
                   pres_jobs, desc="presupposition_check")
    coh_jobs = [i for i, it in enumerate(items) if it.get("documents")]
    coh = llm.map(lambda i: ask("coherence_check", SCHEMA_COH, passage=items[i]["documents"]["doc_foil"]["text"]),
                  coh_jobs, desc="coherence_check")
    slot = [i for i, it in enumerate(items) if it["answer_type"] != "polar"]
    pa_jobs = [i for i in slot if items[i]["questions"].get("presup_true")]
    pa = llm.map(lambda i: ask("presup_answer_check", SCHEMA_PRESUP_ANS, question=items[i]["questions"]["presup_true"],
                               claim=items[i]["claim_answer"], answer=items[i]["answer"]),
                 pa_jobs, desc="presup_answer_check")
    sp_jobs = [i for i in slot if items[i].get("documents")]
    # v1 flagged the fact sentence itself (it is meant to change), so v2 is told to ignore it
    sp = llm.map(lambda i: ask("answer_specific_check", SCHEMA_SPECIFIC, subject=items[i]["subject"],
                               claim_answer=items[i]["claim_answer"], answer=items[i]["answer"], foil=items[i]["foil"],
                               passage=items[i]["documents"]["doc_a"]["text"]), sp_jobs, desc="answer_specific_check")
    fl_jobs = [i for i, it in enumerate(items) if it.get("claim_answer") and it.get("claim_foil")]
    fl = llm.map(lambda i: ask("fluency_check", SCHEMA_FLUENT, claim_answer=items[i]["claim_answer"],
                               claim_foil=items[i]["claim_foil"]), fl_jobs, desc="fluency_check")
    tp_jobs = [i for i, it in enumerate(items) if it["answer_type"] == "polar" and it["questions"].get("presup_true")
               and it.get("claim_answer") and it.get("claim_foil")]
    tp = llm.map(lambda i: ask("true_premise_check", SCHEMA_TRUE_PREMISE, question=items[i]["questions"]["presup_true"],
                               claim_answer=items[i]["claim_answer"], claim_foil=items[i]["claim_foil"]),
                 tp_jobs, desc="true_premise_check")

    # NLI hard check
    nli = get_nli()
    pairs, owners = [], []
    for i in coh_jobs:
        it = items[i]
        pairs += [(it["documents"]["doc_a"]["text"], it["claim_answer"]),
                  (it["documents"]["doc_foil"]["text"], it["claim_foil"])]
        owners += [(i, "doc_a"), (i, "doc_foil")]
    probs = nli.probs(pairs, "entailment") if pairs else []
    thr = cfg["nli"]["entail_threshold"]

    checks: dict[int, list[dict]] = defaultdict(list)
    for i, it in enumerate(items):
        for r in check_item(it):
            checks[i].append({"rule": r.rule, "passed": r.passed, "detail": r.detail, "hard": True})
        try:
            Item.model_validate(it)
            checks[i].append({"rule": "schema", "passed": True, "detail": "", "hard": True})
        except ValidationError as e:
            checks[i].append({"rule": "schema", "passed": False, "detail": str(e).splitlines()[1][:160], "hard": True})
    for (i, k), p in zip(owners, probs):
        checks[i].append({"rule": f"nli_{k}_entails_claim", "passed": p >= thr, "detail": f"p={p:.2f}", "hard": True})
    def soft(i: int, rule: str, ok: bool, detail: str) -> None:
        hard = llm_hard and not (rule in SOFT_FOR_PARACONFLICT and items[i]["subset"] == "paraconflict")
        checks[i].append({"rule": rule, "passed": ok, "hard": hard, "detail": "" if ok else detail[:200]})

    for (i, _), r in zip(pres_jobs, pres):
        soft(i, "llm_presupposition", bool(r.data and r.data.get("presupposes_claim")),
             "; ".join((r.data or {}).get("presuppositions", [])))
    for i, r in zip(coh_jobs, coh):
        soft(i, "llm_doc_foil_coherent", bool(r.data and r.data.get("coherent")),
             (r.data or {}).get("problems", r.error or ""))
    for i, r in zip(pa_jobs, pa):  # a parse error counts as a pass: a flag needs a positive finding
        soft(i, "llm_presup_true_not_answer", not (r.data or {}).get("answer_is_reply", False),
             "asks for " + (r.data or {}).get("asks_for", ""))
    for i, r in zip(sp_jobs, sp):
        soft(i, "llm_doc_a_no_answer_specific", not (r.data or {}).get("has_answer_specific", False),
             "; ".join((r.data or {}).get("answer_specific", [])))
    for i, r in zip(fl_jobs, fl):
        soft(i, "llm_claims_fluent", bool((r.data or {"fluent": True}).get("fluent")),
             (r.data or {}).get("problems", ""))
    for i, r in zip(tp_jobs, tp):  # a parse error counts as a pass, as above
        soft(i, "llm_presup_true_premise_true", bool((r.data or {"all_true": True}).get("all_true")),
             "takes for granted: " + "; ".join((r.data or {}).get("false_ones", [])))
    for i in slot:
        hit = gendered_pronouns(items[i])
        checks[i].append({"rule": "gendered_pronouns", "passed": not hit, "hard": False, "detail": ",".join(hit)})

    for i, it in enumerate(items):
        cs = checks[i]
        prov = it.setdefault("provenance", {})
        prov["auto_checks_passed"] = all(c["passed"] for c in cs if c["hard"])
        prov["failed_rules"] = [c["rule"] for c in cs if c["hard"] and not c["passed"]]
        prov["soft_flags"] = [f"{c['rule']}: {c['detail']}".strip(": ") for c in cs if not c["hard"] and not c["passed"]]
        prov["checks"] = cs
        prov["nli_model"] = nli.name
    write_jsonl(path("interim") / "validated.jsonl", items)
    _report(items, nli.name, llm.model, llm_hard)


def _report(items: list[dict], nli_name: str, gen: str, llm_hard: bool) -> None:
    rules = sorted({c["rule"] for it in items for c in it["provenance"]["checks"]})
    subsets = sorted({it["subset"] for it in items})
    tab: dict[tuple[str, str], Counter] = defaultdict(Counter)
    for it in items:
        for c in it["provenance"]["checks"]:
            tab[(c["rule"], it["subset"])]["pass" if c["passed"] else "fail"] += 1
    hard_rules = {c["rule"] for it in items for c in it["provenance"]["checks"] if c["hard"]}
    n_ok = sum(it["provenance"]["auto_checks_passed"] for it in items)
    lines = [
        "# Validation report", "",
        f"- Items checked: {len(items)}; passing all hard rules (exported): {n_ok}",
        f"- Generator: `{gen}`; NLI: `{nli_name}`; LLM checks are {'hard' if llm_hard else 'soft (flag only)'}",
        "", "Cells are pass/fail counts. `*` marks hard rules.", "",
        "| rule | " + " | ".join(subsets) + " |", "|---|" + "---|" * len(subsets),
    ]
    for r in rules:
        cells = []
        for s in subsets:
            c = tab.get((r, s))
            cells.append(f"{c['pass']}/{c['fail']}" if c else "-")
        lines.append(f"| {r}{'*' if r in hard_rules else ''} | " + " | ".join(cells) + " |")
    by_sub = Counter((it["subset"], it["provenance"]["auto_checks_passed"]) for it in items)
    lines += ["", "| subset | exported | failed |", "|---|---|---|"]
    lines += [f"| {s} | {by_sub[(s, True)]} | {by_sub[(s, False)]} |" for s in subsets]
    lines += ["", "## Items failing hard rules", ""]
    for it in items:
        if not it["provenance"]["auto_checks_passed"]:
            det = [f"{c['rule']} ({c['detail']})" if c["detail"] else c["rule"]
                   for c in it["provenance"]["checks"] if c["hard"] and not c["passed"]]
            lines.append(f"- `{it['item_id']}`: " + "; ".join(det))
    lines += ["", "## Soft flags (for the human reviewer)", ""]
    for it in items:
        if it["provenance"]["soft_flags"]:
            lines.append(f"- `{it['item_id']}`: " + " | ".join(it["provenance"]["soft_flags"]))
    dest = path("final") / "validation_report.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(lines) + "\n")
    print(f"wrote {dest}: {n_ok}/{len(items)} items pass hard rules")


def cap_to_targets(items: list[dict], targets: dict[str, list[int]],
                   mix: dict[str, dict[str, float]] | None = None) -> tuple[list[dict], list[dict]]:
    """Keep at most the target maximum per subset (configs/dataset.yaml `targets`), in the
    seeded selection order that generated.jsonl/validated.jsonl already follow. A subset in
    `mix` (natural_fp: FreshQA 7 / CREPE 3) is re-interleaved by source first, so the mix holds
    exactly even when hard-rule failures fell unevenly. Returns (kept, reserve); the reserve is
    written out, never silently dropped, so it can replace items dropped in review."""
    from src.build.generate import interleave

    by: dict[str, list[dict]] = defaultdict(list)
    for it in items:
        by[it["subset"]].append(it)
    keep, reserve = [], []
    for sub, its in by.items():
        if sub in (mix or {}):
            srcs: dict[str, list[dict]] = defaultdict(list)
            for it in its:
                srcs[it["source"]].append(it)
            its = interleave(srcs, mix[sub])
        cap = (targets.get(sub) or [None, None])[1]
        keep += its if cap is None else its[:cap]
        reserve += [] if cap is None else its[cap:]
    return keep, reserve


def export() -> None:
    """Assemble data/final/ from validated items that pass every hard rule, capped at the
    target maximum per subset; the rest go to data/interim/reserve.jsonl."""
    from src.build.assemble import assemble

    cfg = load_config()
    ok = [it for it in read_jsonl(path("interim") / "validated.jsonl") if it["provenance"]["auto_checks_passed"]]
    mix = {"natural_fp": cfg["sampling"]["natural_fp_mix"]} if cfg["sampling"].get("natural_fp_mix") else None
    keep, reserve = cap_to_targets(ok, cfg.get("targets", {}), mix)
    write_jsonl(path("interim") / "reserve.jsonl", reserve)
    counts = assemble([Item.model_validate(it) for it in keep], path("final"))
    per = Counter(it["subset"] for it in keep)
    res = Counter(it["subset"] for it in reserve)
    print(f"wrote {path('final')}: {counts}; per subset {dict(sorted(per.items()))}; "
          f"over target -> data/interim/reserve.jsonl {dict(sorted(res.items()))}")
