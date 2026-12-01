"""M4: automatic validation (Section 10) -> data/interim/validated.jsonl + validation_report.md.

Hard rules (an item failing any of them is not exported):
  * code rules from Sections 6-7 (src.build.rules): minimal pairs, leakage, explicit
    templates, document swap, lengths, titles
  * schema validity (src.schema.Item)
  * NLI entailment: doc_a |= claim_answer and doc_foil |= claim_foil (DeBERTa-v3 MNLI)
Soft checks (flagged for the human reviewer, pre-filled in review_sheet.csv `notes`):
  * LLM presupposition check (rule 2) and LLM coherence check on doc_foil. With a small
    generator these self-checks are unreliable, so they flag instead of drop; set
    validation.llm_checks_hard: true in configs/dataset.yaml to make them hard.
"""
from __future__ import annotations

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
    pres_jobs = [(i, t) for i, it in enumerate(items) if (t := _presup_target(it))]
    pres = llm.map(lambda j: llm.prompt("presupposition_check", json_schema=SCHEMA_PRESUP,
                                        question=j[1][0], claim=j[1][1]), pres_jobs, desc="presupposition_check")
    coh_jobs = [i for i, it in enumerate(items) if it.get("documents")]
    coh = llm.map(lambda i: llm.prompt("coherence_check", json_schema=SCHEMA_COH,
                                       passage=items[i]["documents"]["doc_foil"]["text"]), coh_jobs,
                  desc="coherence_check")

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
    for (i, _), r in zip(pres_jobs, pres):
        ok = bool(r.data and r.data.get("presupposes_claim"))
        checks[i].append({"rule": "llm_presupposition", "passed": ok, "hard": llm_hard,
                          "detail": "" if ok else "; ".join((r.data or {}).get("presuppositions", []))[:200]})
    for i, r in zip(coh_jobs, coh):
        ok = bool(r.data and r.data.get("coherent"))
        checks[i].append({"rule": "llm_doc_foil_coherent", "passed": ok, "hard": llm_hard,
                          "detail": "" if ok else (r.data or {}).get("problems", r.error or "")[:200]})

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


def export() -> None:
    """Assemble data/final/ from validated items that pass every hard rule."""
    from src.build.assemble import assemble

    items = [Item.model_validate(it) for it in read_jsonl(path("interim") / "validated.jsonl")
             if it["provenance"]["auto_checks_passed"]]
    counts = assemble(items, path("final"))
    print(f"wrote {path('final')}: {counts}")
