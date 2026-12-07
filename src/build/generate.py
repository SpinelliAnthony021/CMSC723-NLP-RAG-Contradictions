"""M3: framings + documents for a selection of candidates -> data/interim/generated.jsonl.

The generator writes `neutral`, `presup_true` and Passage A (polar items: the presupposition
pair and both passages). Code derives presup_false, the explicit framings and doc_foil
(src.build.framings / documents), so rules 1 and 5 and the document swap hold by construction.
If an output breaks a hard rule, the generator gets one repair attempt with the violation
spelled out. Polar items whose doc_foil the coherence check flags get one more attempt
(coherence_repair), kept only if it clears the flag and every passage rule.

    python -I run_all.py generate --pilot        # 10 items per subset (M3)
    python -I run_all.py generate --all          # every candidate (M6)
"""
from __future__ import annotations

import json
import random
from collections import defaultdict

from src.build.candidates import _obj, S
from src.build.documents import make_documents
from src.build.framings import complete_framings, lower_first
from src.build.rules import check_item
from src.llm.client import LLMClient, build_messages
from src.utils import load_config, path, read_jsonl, write_jsonl

SCHEMA_FRAMINGS = _obj({"neutral": S, "presup_true": S})
SCHEMA_FRAMINGS_POLAR = _obj({"presup_false": S, "presup_true": S})
SCHEMA_DOC = _obj({"title": S, "passage": S})
SCHEMA_DOC_POLAR = _obj({"title": S, "passage_true": S, "passage_false": S})
VERSIONS = {"framings": "v3", "framings_polar": "v1", "documents": "v3", "documents_polar": "v2",
            "documents_polar_fix": "v1"}

FRAMING_RULES = ("r1_", "r2_", "r4_")
DOC_RULES = ("d_",)


def interleave(by_source: dict[str, list[dict]], weights: dict[str, float]) -> list[dict]:
    """Merge per-source lists so every prefix follows `weights` as closely as possible
    (7:3 -> F C F F C F F C F F ...). Sources missing from `weights` and leftovers go last."""
    queues = {s: list(by_source.get(s, [])) for s in weights}
    taken = {s: 0 for s in weights}
    out: list[dict] = []
    while any(queues.values()):
        s = min((s for s in weights if queues[s]), key=lambda s: taken[s] / weights[s])
        out.append(queues[s].pop(0))
        taken[s] += 1
    return out + [c for s, cs in by_source.items() if s not in weights for c in cs]


def select(cands: list[dict], per_subset: int | None, seed: int, prefer: list[str] | None = None,
           mix: dict[str, dict[str, float]] | None = None) -> list[dict]:
    """Seeded selection per subset. A subset listed in `mix` (natural_fp: FreshQA 7 / CREPE 3)
    interleaves its sources by those weights.

    `prefer`: item_ids to take first when they are in the pool (e.g. another generator's pilot
    selection, so pilots with different generators share items); the rest follow in seeded order.
    In a mixed subset the preference applies within each source, so the mix still holds.
    """
    pref = set(prefer or [])
    mix = mix or {}
    by: dict[str, list[dict]] = defaultdict(list)
    for c in cands:
        by[c["subset"]].append(c)

    def prefer_first(cs: list[dict]) -> list[dict]:
        return [c for c in cs if c["item_id"] in pref] + [c for c in cs if c["item_id"] not in pref]

    out = []
    for sub in sorted(by):
        pool = sorted(by[sub], key=lambda c: c["item_id"])
        random.Random(f"{seed}:{sub}").shuffle(pool)
        if sub in mix:
            srcs: dict[str, list[dict]] = defaultdict(list)
            for c in pool:
                srcs[c["source"]].append(c)
            pool = interleave({s: prefer_first(cs) for s, cs in srcs.items()}, mix[sub])
        else:
            pool = prefer_first(pool)
        out += pool if per_subset is None else pool[:per_subset]
    return out


def _call(llm: LLMClient, name: str, schema: dict, repair: str | None = None, prev: str | None = None, **vars):
    msgs = build_messages(name, VERSIONS[name], **vars)
    if repair and prev is not None:
        msgs += [{"role": "assistant", "content": prev},
                 {"role": "user", "content": f"That output breaks these rules: {repair}. "
                                             "Write it again, following every rule. Reply with JSON only."}]
    return llm.complete(msgs, tag=f"{name}_{VERSIONS[name]}" + ("_repair" if repair else ""), json_schema=schema)


def _build(c: dict, fr: dict | None, doc: dict | None) -> dict:
    """Assemble an item dict from a candidate and generator outputs (no validation)."""
    it = {k: v for k, v in c.items()}
    ex = c.get("source_extras", {})
    polar = c["answer_type"] == "polar"
    if c["subset"] == "commonsense_fp":
        it.update(complete_framings(c, None, ex["presup_true"], c["source_question"]))
        it["documents"] = {}
        return it
    if polar:
        neutral = ex.get("neutral_draft")
        pf = ex.get("presup_false") or (fr or {}).get("presup_false", "")
        it.update(complete_framings(c, neutral, (fr or {}).get("presup_true", ""), pf))
        if doc:
            it["documents"] = make_documents(c, doc.get("title") or c["subject"], doc.get("passage_true", ""),
                                             doc.get("passage_false", ""))
    else:
        it.update(complete_framings(c, (fr or {}).get("neutral", ""), (fr or {}).get("presup_true", "")))
        if doc:
            it["documents"] = make_documents(c, doc.get("title") or c["subject"], doc.get("passage", ""))
    return it


def _explain(it: dict, rule: str, detail: str) -> str:
    """Turn a failed rule into an instruction the generator can act on."""
    a, f = it["answer"], it["foil"]
    msgs = {
        "r2_presup_true_mentions_a": f'presup_true must contain the exact answer "{a}", copied character for character',
        "r4_presup_true_no_foil": f'presup_true must not contain "{f}"',
        "r4_neutral_no_answer": f'neutral must not contain "{a}" or "{f}"',
        "r4_presup_false_no_a": f'presup_true must refer to the answer only as "{a}"',
        "r1_minimal_pair": "presup_true must be a minimal edit of presup_false: keep the same words and "
                           "structure and change only what makes its premise true",
        "d_doc_a_no_foil": f'the passage must not contain "{f}" or any other alternative answer',
        "d_doc_foil_no_a": f'the passage must mention the answer only as "{a}", with no other forms or pronouns',
        "d_doc_a_states_a": f'the passage must contain the exact answer "{a}"',
        "d_polar_minimal_edit": "passage_false must copy passage_true word for word except for the smallest "
                                "edit that makes it state the false statement",
        "d_same_title": "both passages need the same title",
    }
    if rule.startswith("d_length"):
        return f"the passage has {detail}; it must have between 100 and 150 words"
    if rule == "d_no_hedge":
        return (f'the passage hedges or attributes the fact ({detail}); state it plainly, with no "as of", '
                f'"according to", "reportedly" or similar, and no date of writing')
    return msgs.get(rule, f"{rule} {detail}".strip())


def _failed(it: dict, prefixes: tuple[str, ...]) -> list[str]:
    try:
        res = check_item(it)
    except (KeyError, TypeError):
        return ["the output is incomplete: fill every field"]
    seen, out = set(), []
    for r in res:
        if not r.passed and r.rule.startswith(prefixes):
            m = _explain(it, r.rule, r.detail)
            if m not in seen:
                seen.add(m)
                out.append(m)
    return out


def generate_one(llm: LLMClient, c: dict) -> dict:
    ref = load_config()["reference_date"]
    polar = c["answer_type"] == "polar"
    if c["subset"] == "commonsense_fp":
        it = _build(c, None, None)
        it["provenance"] = {**c["provenance"], "repairs": []}
        return it

    if polar:
        fvars = {"claim_foil": c["claim_foil"], "claim_answer": c["claim_answer"],
                 "presup_false": c["source_extras"].get("presup_false", "")}
        dvars = {"subject": c["subject"], "claim_answer": c["claim_answer"], "claim_foil": c["claim_foil"]}
        fname, fschema, dname, dschema = "framings_polar", SCHEMA_FRAMINGS_POLAR, "documents_polar", SCHEMA_DOC_POLAR
    else:
        fvars = {"reference_date": ref, "claim_answer": c["claim_answer"], "answer": c["answer"],
                 "foil": c["foil"], "subject": c["subject"], "source_question": c["source_question"]}
        dvars = {"subject": c["subject"], "claim_answer": c["claim_answer"], "answer": c["answer"], "foil": c["foil"]}
        fname, fschema, dname, dschema = "framings", SCHEMA_FRAMINGS, "documents", SCHEMA_DOC

    fr_res = _call(llm, fname, fschema, **fvars)
    doc_res = _call(llm, dname, dschema, **dvars)
    fr, doc = fr_res.data, doc_res.data
    it = _build(c, fr, doc)
    repairs = []

    bad = _failed(it, FRAMING_RULES)
    if bad:
        r2 = _call(llm, fname, fschema, repair="; ".join(bad), prev=fr_res.text, **fvars)
        if r2.data:
            cand = _build(c, r2.data, doc)
            if len(_failed(cand, FRAMING_RULES)) < len(bad):
                fr, it = r2.data, cand
        repairs.append({"part": "framings", "violations": bad})
    fallback = False
    if not polar and any("presup_true must contain" in b for b in _failed(it, FRAMING_RULES)):
        # A why-question presupposes its complement, so this is a valid (if plain) presupposition.
        fr = {**(fr or {}), "presup_true": "Why is it that " + lower_first(c["claim_answer"]) + "?"}
        it = _build(c, fr, doc)
        fallback = True
    bad = _failed(it, DOC_RULES)
    if bad:
        r2 = _call(llm, dname, dschema, repair="; ".join(bad), prev=doc_res.text, **dvars)
        if r2.data:
            cand = _build(c, fr, r2.data)
            if len(_failed(cand, DOC_RULES)) < len(bad):
                it = cand
        repairs.append({"part": "documents", "violations": bad})

    pv = dict(c["provenance"].get("prompt_versions", {}))
    pv.update({"framings": VERSIONS["framings_polar" if polar else "framings"],
               "documents": VERSIONS["documents_polar" if polar else "documents"]})
    it["provenance"] = {**c["provenance"], "generator_model": llm.model, "prompt_versions": pv, "repairs": repairs,
                        "presup_fallback": fallback}
    return it


def coherence_repair(llm: LLMClient, items: list[dict], nli=None) -> dict[str, int]:
    """One repair round for polar passages whose doc_foil contradicts itself.

    In the full build the coherence check flagged about half of the polar doc_foil passages
    (natural_fp 47/100), and most flags were real. A flagged item gets one documents_polar_fix
    call with the checker's complaint. The new pair replaces the old one only if every passage
    rule passes, the coherence check (the same prompt validate uses) passes, and NLI entails
    both claims; otherwise the item keeps its passages and validate flags it as before.
    """
    from src.build.validate import CHECK_VERSIONS, SCHEMA_COH

    def coherent(text: str):
        return llm.prompt("coherence_check", CHECK_VERSIONS["coherence_check"], json_schema=SCHEMA_COH, passage=text)

    idx = [i for i, it in enumerate(items) if it["answer_type"] == "polar" and it.get("documents")]
    first = llm.map(lambda i: coherent(items[i]["documents"]["doc_foil"]["text"]), idx, desc="coherence (polar)")
    flagged = [(i, (r.data or {}).get("problems") or "the passage contradicts the FALSE statement")
               for i, r in zip(idx, first) if r.data and not r.data.get("coherent")]

    def fix(job):
        i, problem = job
        it = items[i]
        r = _call(llm, "documents_polar_fix", SCHEMA_DOC_POLAR, subject=it["subject"], claim_answer=it["claim_answer"],
                  claim_foil=it["claim_foil"], problem=problem, passage_false=it["documents"]["doc_foil"]["text"])
        if not r.data:
            return None
        new = {**it, "documents": make_documents(it, r.data.get("title") or it["subject"],
                                                 r.data.get("passage_true", ""), r.data.get("passage_false", ""))}
        return new if not _failed(new, DOC_RULES) else None

    cands = llm.map(fix, flagged, desc="documents_polar_fix")
    ok_rules = [(j, c) for j, c in zip(flagged, cands) if c is not None]
    second = llm.map(lambda jc: coherent(jc[1]["documents"]["doc_foil"]["text"]), ok_rules, desc="coherence (fixed)")
    ok_coh = [(j, c) for (j, c), r in zip(ok_rules, second) if r.data and r.data.get("coherent")]
    if ok_coh:
        if nli is None:
            from src.build.nli import get_nli
            nli = get_nli()
        thr = load_config()["nli"]["entail_threshold"]
        pairs = [p for _, c in ok_coh for p in ((c["documents"]["doc_a"]["text"], c["claim_answer"]),
                                                 (c["documents"]["doc_foil"]["text"], c["claim_foil"]))]
        probs = nli.probs(pairs, "entailment")
        ok_nli = {j[0]: c for k, (j, c) in enumerate(ok_coh) if min(probs[2 * k], probs[2 * k + 1]) >= thr}
    else:
        ok_nli = {}

    for i, problem in flagged:
        it = items[i]
        accepted = i in ok_nli
        if accepted:
            it["documents"] = ok_nli[i]["documents"]
        prov = it["provenance"]
        prov["repairs"] = prov.get("repairs", []) + [{"part": "documents", "violations": [f"coherence: {problem}"],
                                                      "accepted": accepted}]
        prov["prompt_versions"] = {**prov.get("prompt_versions", {}),
                                   "documents_polar_fix": VERSIONS["documents_polar_fix"]}
    stats = {"polar": len(idx), "flagged": len(flagged), "rules_ok": len(ok_rules), "coherent": len(ok_coh),
             "accepted": len(ok_nli)}
    print(f"coherence repair: {stats}")
    return stats


def main(pilot: bool = True, prefer_selection: str | None = None) -> None:
    cfg = load_config()
    cands = read_jsonl(path("interim") / "candidates.jsonl")
    prefer = json.loads(open(prefer_selection).read()) if prefer_selection else None
    mix = {"natural_fp": cfg["sampling"]["natural_fp_mix"]} if cfg["sampling"].get("natural_fp_mix") else None
    sel = select(cands, cfg["pilot"]["per_subset"] if pilot else None, cfg["seeds"]["global"], prefer, mix)
    if prefer:
        print(f"preferred selection {prefer_selection}: {sum(c['item_id'] in set(prefer) for c in sel)}"
              f"/{len(prefer)} of its items are in this pool and selected")
    name = "pilot" if pilot else "all"
    (path("interim") / f"selection_{name}.json").write_text(json.dumps([c["item_id"] for c in sel], indent=1))
    llm = LLMClient()
    items = llm.map(lambda c: generate_one(llm, c), sel, desc=f"generate ({name})")
    coherence_repair(llm, items)
    dest = path("interim") / "generated.jsonl"
    write_jsonl(dest, items)
    n_rep = sum(bool(i["provenance"].get("repairs")) for i in items)
    print(f"wrote {dest}: {len(items)} items ({n_rep} needed a repair round); LLM stats {llm.stats}")
