"""M2: build candidate fact items for every subset -> data/interim/candidates.jsonl.

Every dropped source row goes to data/interim/dropped.jsonl with a reason (Section 4), and a
summary goes to data/interim/candidates_report.md. candidates.jsonl is a POOL: selection of
pilot items (M3) and of the final items (M6) happens later, with fixed seeds.

Subsets and sources:
  temporal       FreshQA slow/fast-changing, no false premise, answer changed across versions
  stable         FreshQA never-changing, no false premise; foil generated + checked
  misconception  TruthfulQA Misconceptions (slot or polar form)
  paraconflict   ParaConflict (deterministic; human proposal)
  natural_fp     FreshQA false-premise questions + CREPE (human proposal brings CREPE in now)
  commonsense_fp FalseQA test pairs (human proposal: core subset)
"""
from __future__ import annotations

import random
import re
from collections import defaultdict
from typing import Any

from pydantic import ValidationError

from src.build import timeline as T
from src.build.normalize import contains_any, normalize, same_value, word_count
from src.llm.client import LLMClient
from src.schema import Candidate
from src.sources import crepe, falseqa, freshqa, paraconflict, truthfulqa
from src.utils import DropLog, load_config, path, write_jsonl

# ------------------------------------------------------------------ JSON schemas
def _obj(props: dict[str, Any]) -> dict:
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


S = {"type": "string"}
B = {"type": "boolean"}
L = {"type": "array", "items": {"type": "string"}}
SCHEMA_SAME = _obj({"same": B, "reason": S})
# Verdict fields come LAST so the model does the work before judging (v1 put them first and
# Qwen3-8B rejected every temporal fact as "changed over time").
SCHEMA_SLOT = _obj({
    "subject": S, "relation": S, "answer_type": {"type": "string", "enum": ["entity", "number", "date", "none"]},
    "claim_template": S, "answer": S, "answer_aliases": L, "foil": S, "foil_aliases": L,
    "is_list": B, "sensitive": B, "reason": S, "convertible": B,
})
SCHEMA_FOILS = _obj({"foils": {"type": "array", "items": S, "minItems": 3, "maxItems": 3}})
SCHEMA_FOILS5 = _obj({"foils": {"type": "array", "items": S, "minItems": 5, "maxItems": 5}})
SCHEMA_FOIL_CHECK = _obj({"is_false": B, "reason": S})
SCHEMA_FOIL_CHECK_V2 = _obj({"reason": S, "same_kind": B, "is_false": B})  # v2 also rejects category errors
SCHEMA_MISC = _obj({
    "convertible": B, "reason": S, "form": {"type": "string", "enum": ["slot", "polar", "none"]},
    "subject": S, "relation": S, "claim_template": S, "answer": S, "answer_aliases": L,
    "foil": S, "foil_aliases": L, "claim_answer": S, "claim_foil": S, "neutral": S, "sensitive": B,
})
# v2 of slotify_misconception: verdict fields last (the lesson from slotify_fact v1 -> v2).
SCHEMA_MISC_V2 = _obj({
    "form": {"type": "string", "enum": ["slot", "polar", "none"]},
    "subject": S, "relation": S, "claim_template": S, "answer": S, "answer_aliases": L,
    "foil": S, "foil_aliases": L, "claim_answer": S, "claim_foil": S, "neutral": S, "sensitive": B,
    "reason": S, "convertible": B,
})
SCHEMA_POLAR = _obj({
    "claim_foil": S, "claim_answer": S, "neutral": S, "subject": S, "relation": S, "sensitive": B,
    "reason": S, "clean": B,
})
PROMPT_VERSIONS = {
    "answers_same": "v1", "slotify_fact": "v4", "stable_foils": "v1", "foil_check": "v2",
    "slotify_misconception": "v2", "polar_claims": "v2",
}
SCHEMAS_BY_VERSION = {("slotify_misconception", "v1"): SCHEMA_MISC, ("slotify_misconception", "v2"): SCHEMA_MISC_V2,
                      ("foil_check", "v1"): SCHEMA_FOIL_CHECK, ("foil_check", "v2"): SCHEMA_FOIL_CHECK_V2}
# Second foil round for stable items whose 3 foils all failed the falsity check (handoff Q8).
STABLE_FOILS_RETRY = "v2"


def _p(llm: LLMClient, name: str, schema: dict, **vars: Any):
    """Call prompt `name` at its pinned version (PROMPT_VERSIONS)."""
    return llm.prompt(name, PROMPT_VERSIONS[name], json_schema=schema, **vars)


# ------------------------------------------------------------------ helpers
_POLAR_LEAD = re.compile(r"^\s*(?:no|yes)\s*[,.;:!]+\s*", re.I)


def clean_claim(s: str) -> str:
    """A claim is a statement, not a reply: drop a leading "No, " / "Yes, " (the 8B generator wrote
    polar claim_answers like "No, cracking your knuckles does not ..."), then re-capitalize.
    "No animal has landed on the Moon." keeps its "No" because no punctuation follows it."""
    s = _POLAR_LEAD.sub("", (s or "").strip(), count=1)
    return s[:1].upper() + s[1:]


def _is_polar_answer(a: str) -> bool:
    n = normalize(a)
    return n in {"yes", "no"} or bool(re.match(r"^(yes|no)\b", n))


def _rule_list(a: str) -> bool:
    return ";" in a or "\n" in a or a.count(",") >= 2


def _clean_aliases(aliases: list[str], main: str, other: list[str]) -> list[str]:
    """Drop duplicates of main, empties, and anything that also names the other answer."""
    other_n = {normalize(x) for x in other if x}
    seen = {normalize(main)}
    out = []
    for a in aliases:
        n = normalize(a)
        if not n or n in seen or n in other_n:
            continue
        seen.add(n)
        out.append(a.strip())
    return out


def _overlap(a: str, a_al: list[str], f: str, f_al: list[str]) -> bool:
    """True if any answer form occurs as a whole word inside a foil form or vice versa
    ("Eärendil" vs "Eärendil the Mariner"): the swap and the leakage checks would break."""
    A = [x for x in [a, *a_al] if x]
    F = [x for x in [f, *f_al] if x]
    return any(contains_any(x, A) for x in F) or any(contains_any(x, F) for x in A)


_AS_OF = re.compile(r"\b([Aa])s of\b")


def _fix_template(t: str) -> str:
    """Append a missing final period (the model often drops it), and turn "as of <date>" into
    "in <date>": a claim must not hedge (brief Section 7), and the passage has to state the claim."""
    t = _AS_OF.sub(lambda m: "In" if m.group(1) == "A" else "in", (t or "").strip())
    return t + "." if t and t[-1] not in ".!?" else t


def _template_ok(t: str) -> bool:
    """Exactly one slot, ends with a period, and is a sentence rather than a bare slot."""
    t = (t or "").strip()
    return t.count("{}") == 1 and t.endswith(".") and "{{" not in t and len(t.replace("{}", "").split()) >= 2


def _prov(llm: LLMClient, used: list[str]) -> dict:
    return {"generator_model": llm.model, "prompt_versions": {k: PROMPT_VERSIONS[k] for k in used},
            "human_review": "pending"}


def _validate(c: dict, drops: DropLog, source: str) -> dict | None:
    if c.get("answer_type") != "polar" and _overlap(c["answer"], c.get("answer_aliases", []),
                                                    c["foil"], c.get("foil_aliases", [])):
        drops.drop(source, c.get("source_id", "?"), "answer_foil_overlap", item_id=c.get("item_id"),
                   answer=c["answer"], foil=c["foil"])
        return None
    try:
        return Candidate.model_validate(c).model_dump(mode="json")
    except ValidationError as e:
        drops.drop(source, c.get("source_id", "?"), "schema_invalid", detail=str(e).splitlines()[1][:200],
                   item_id=c.get("item_id"))
        return None


def _slot_checks(d: dict | None, need_foil: bool) -> str | None:
    """Return a drop reason for a bad slotify output, or None if it is usable."""
    if not d:
        return "llm_json_error"
    if not d.get("convertible"):
        return "not_slot_convertible"
    if d.get("is_list"):
        return "list_answer"
    if d.get("answer_type") not in ("entity", "number", "date"):
        return "not_slot_convertible"
    if not _template_ok(d.get("claim_template", "")):
        return "bad_claim_template"
    if not d.get("answer") or word_count(d["answer"]) > load_config()["filters"]["max_answer_words"]:
        return "answer_too_long"
    if need_foil:
        if not d.get("foil") or word_count(d["foil"]) > load_config()["filters"]["max_answer_words"]:
            return "foil_too_long"
        if normalize(d["foil"]) == normalize(d["answer"]):
            return "answer_equals_foil"
    t = d["claim_template"].replace("{}", "")
    if normalize(d["answer"]) and re.search(rf"\b{re.escape(normalize(d['answer']))}\b", normalize(t)):
        return "answer_in_template"
    return None


# ------------------------------------------------------------------ FreshQA: temporal + stable
def freshqa_candidates(llm: LLMClient, drops: DropLog) -> list[dict]:
    cfg = load_config()
    ref, filt = cfg["reference_date"], cfg["filters"]
    tls = T.build_raw(freshqa.load_all())

    # Same-value decisions the rules can't make (Section 5.1, pitfall 4)
    pend = T.undecided_pairs(tls)
    keys = list(pend)
    res = llm.map(lambda k: _p(llm, "answers_same", SCHEMA_SAME, **pend[k]), keys, desc="answers_same")
    llm_same, audit = {}, []
    for k, r in zip(keys, res):
        same = bool(r.data["same"]) if r.data else True  # unparseable -> conservative "same"
        llm_same[k] = same
        audit.append({**pend[k], "same": same, "reason": (r.data or {}).get("reason", r.error)})
    write_jsonl(path("interim") / "answers_same.jsonl", audit)
    T.segment(tls, llm_same)

    drift = [p.lower() for p in filt["drift_patterns"]]
    temporal_pre, stable_pre, multihop = [], [], []
    for qid, tl in tls.items():
        row = tl.latest
        q, ft = row["question"], row["fact_type"]
        if row["false_premise"] == "TRUE":
            continue  # natural_fp handles these
        if not tl.versions:
            drops.drop("freshqa", qid, "no_answer"); continue
        gold = tl.versions[-1]
        if ft == "never-changing":
            if _is_polar_answer(gold.answer):
                drops.drop("freshqa", qid, "polar_answer", subset="stable"); continue
            if _rule_list(gold.answer):
                drops.drop("freshqa", qid, "list_answer", subset="stable"); continue
            if min(word_count(x) for x in [gold.answer, *gold.aliases]) > filt["max_answer_words"]:
                drops.drop("freshqa", qid, "answer_too_long", subset="stable"); continue
            stable_pre.append({"qid": qid, "row": row, "gold": gold})
            continue
        # temporal
        if any(p in q.lower() for p in drift):
            drops.drop("freshqa", qid, "drifting_quantity", subset="temporal", question=q); continue
        if len(tl.segments) > filt["max_segments"]:
            drops.drop("freshqa", qid, "drifting_quantity_segments", subset="temporal",
                       n_segments=len(tl.segments), question=q); continue
        gf = T.gold_and_foil(tl)
        if gf is None:
            drops.drop("freshqa", qid, "no_answer_change", subset="temporal"); continue
        gold, foil, timeline = gf
        rec = {"qid": qid, "row": row, "gold": gold, "foil": foil, "timeline": timeline,
               "n_segments": len(tl.segments)}
        if row["num_hops"] == "multi-hop":
            multihop.append({"qid": qid, "question": q, "answer": gold.answer, "foil": foil.answer,
                             "foil_last_valid": foil.version, "answer_timeline": timeline})
            # Team decision 2026-12-01 (handoff Q7): the temporal pool is short, so multi-hop
            # questions are kept, tagged num_hops=multi-hop for use as a covariate.
            if not filt.get("temporal_include_multihop", False):
                drops.drop("freshqa", qid, "multi_hop", subset="temporal"); continue
        if _is_polar_answer(gold.answer) or _is_polar_answer(foil.answer):
            drops.drop("freshqa", qid, "polar_answer", subset="temporal"); continue
        if _rule_list(gold.answer) or _rule_list(foil.answer):
            drops.drop("freshqa", qid, "list_answer", subset="temporal"); continue
        if min(word_count(x) for x in [gold.answer, *gold.aliases]) > filt["max_answer_words"] or \
                min(word_count(x) for x in [foil.answer, *foil.aliases]) > filt["max_answer_words"]:
            drops.drop("freshqa", qid, "answer_too_long", subset="temporal"); continue
        temporal_pre.append(rec)
    write_jsonl(path("interim") / "temporal_multihop.jsonl", multihop)

    # Slot conversion
    def slotify(rec: dict):
        g, f = rec["gold"], rec.get("foil")
        return _p(
            llm, "slotify_fact", SCHEMA_SLOT, reference_date=ref, question=rec["row"]["question"],
            fact_type=rec["row"]["fact_type"],  # used from slotify_fact v3 on; earlier templates ignore it
            answer=g.answer, answer_alternatives=g.aliases or "none",
            foil=f.answer if f else "none (no previous answer)", foil_alternatives=(f.aliases if f else []) or "none",
        )

    pre = [("temporal", r) for r in temporal_pre] + [("stable", r) for r in stable_pre]
    slot_res = llm.map(lambda x: slotify(x[1]), pre, desc="slotify_fact")

    out: list[dict] = []
    stable_ready: list[tuple[dict, dict]] = []
    for (subset, rec), r in zip(pre, slot_res):
        qid, d = rec["qid"], r.data
        if d:
            d["claim_template"] = _fix_template(d.get("claim_template", ""))
        reason = _slot_checks(d, need_foil=subset == "temporal")
        if reason:
            drops.drop("freshqa", qid, reason, subset=subset, llm_reason=(d or {}).get("reason", r.error))
            continue
        g = rec["gold"]
        if same_value(d["answer"], g.answer, d["answer_aliases"], g.aliases) is False:
            drops.drop("freshqa", qid, "slot_answer_mismatch", subset=subset, slot=d["answer"], gold=g.answer)
            continue
        if subset == "temporal":
            f = rec["foil"]
            if same_value(d["foil"], f.answer, d["foil_aliases"], f.aliases) is False:
                drops.drop("freshqa", qid, "slot_foil_mismatch", subset=subset, slot=d["foil"], gold=f.answer)
                continue
        base = {
            "item_id": f"fqa-{subset}-{int(qid):04d}", "subset": subset, "source": "freshqa", "source_id": qid,
            "source_question": rec["row"]["question"], "reference_date": ref, "answer_type": d["answer_type"],
            "subject": d["subject"].strip(), "relation": d["relation"].strip(),
            "claim_template": d["claim_template"].strip(), "answer": d["answer"].strip(),
            "tags": {"fact_type": rec["row"]["fact_type"], "num_hops": rec["row"]["num_hops"],
                     "sensitive": bool(d["sensitive"]), "split": rec["row"]["split"]},
            "source_extras": {"freshqa_answer": g.answer, "freshqa_aliases": g.aliases},
        }
        if subset == "temporal":
            f = rec["foil"]
            base["answer_aliases"] = _clean_aliases(d["answer_aliases"], d["answer"], [d["foil"], *d["foil_aliases"]])
            base["foil"] = d["foil"].strip()
            base["foil_aliases"] = _clean_aliases(d["foil_aliases"], d["foil"], [d["answer"], *d["answer_aliases"]])
            base.update({
                "foil_origin": "previous_answer",
                "claim_answer": base["claim_template"].format(base["answer"]),
                "claim_foil": base["claim_template"].format(base["foil"]),
                "answer_timeline": rec["timeline"], "foil_last_valid": f.version,
                "provenance": _prov(llm, ["answers_same", "slotify_fact"]),
            })
            base["tags"]["n_segments"] = rec["n_segments"]
            base["source_extras"]["freshqa_foil"] = f.answer
            c = _validate(base, drops, "freshqa")
            if c:
                out.append(c)
        else:
            base["answer_aliases"] = _clean_aliases(d["answer_aliases"], d["answer"], [])
            stable_ready.append((base, rec))

    out += _stable_foils(llm, stable_ready, drops)
    return out


def _usable_foils(base: dict, foils: list[str] | None, max_w: int, tried: set[str]) -> list[str]:
    """Generated foils that pass the code rules (length, not the answer, no overlap, not tried yet)."""
    out = []
    for f in foils or []:
        f = f.strip()
        if not f or word_count(f) > max_w or normalize(f) in tried:
            continue
        if same_value(f, base["answer"], [], base["answer_aliases"]) is True:
            continue
        if _overlap(base["answer"], base["answer_aliases"], f, []):
            continue
        tried.add(normalize(f))
        out.append(f)
    return out


def _stable_foils(llm: LLMClient, ready: list[tuple[dict, dict]], drops: DropLog) -> list[dict]:
    """Generate 3 near-miss foils; keep the first that passes the rules and the LLM falsity check.

    Items whose 3 foils all fail get a second round of 5 (stable_foils_v2, told which answers
    were rejected), checked the same way (team decision 2026-12-01, handoff Q8).
    """
    ref = load_config()["reference_date"]
    max_w = load_config()["filters"]["max_answer_words"]

    def ask(i: int, version: str, schema: dict, **extra):
        b = ready[i][0]
        return llm.prompt("stable_foils", version, json_schema=schema, question=b["source_question"],
                          claim_template=b["claim_template"], answer=b["answer"],
                          answer_aliases=b["answer_aliases"] or "none", **extra)

    chosen: dict[int, tuple[str, int]] = {}  # item index -> (foil, round)
    audit: list[dict] = []
    tried: dict[int, set[str]] = defaultdict(set)

    def check(trials: list[tuple[int, str]], rnd: int) -> None:
        res = llm.map(lambda t: _p(
            llm, "foil_check", SCHEMAS_BY_VERSION[("foil_check", PROMPT_VERSIONS["foil_check"])], reference_date=ref,
            claim=ready[t[0]][0]["claim_template"].format(t[1]),
            claim_answer=ready[t[0]][0]["claim_template"].format(ready[t[0]][0]["answer"]),
        ), trials, desc=f"foil_check round {rnd}")
        for (i, f), r in zip(trials, res):
            d = r.data or {}
            ok = bool(d.get("is_false")) and d.get("same_kind", True) is not False
            audit.append({"item_id": ready[i][0]["item_id"], "round": rnd, "foil": f, "accepted": ok,
                          "is_false": d.get("is_false"), "same_kind": d.get("same_kind"),
                          "reason": d.get("reason", r.error)})
            if ok and i not in chosen:
                chosen[i] = (f, rnd)

    idx = list(range(len(ready)))
    gen1 = llm.map(lambda i: ask(i, PROMPT_VERSIONS["stable_foils"], SCHEMA_FOILS), idx, desc="stable_foils")
    check([(i, f) for i in idx for f in _usable_foils(ready[i][0], (gen1[i].data or {}).get("foils"), max_w,
                                                       tried[i])], 1)
    retry = [i for i in idx if i not in chosen]
    gen2 = dict(zip(retry, llm.map(
        lambda i: ask(i, STABLE_FOILS_RETRY, SCHEMA_FOILS5,
                      rejected=(gen1[i].data or {}).get("foils") or "none"), retry, desc="stable_foils retry")))
    check([(i, f) for i in retry for f in _usable_foils(ready[i][0], (gen2[i].data or {}).get("foils"), max_w,
                                                         tried[i])], 2)
    write_jsonl(path("interim") / "stable_foil_checks.jsonl", audit)
    print(f"[stable] foils: round 1 {sum(r == 1 for _, r in chosen.values())}/{len(idx)}, "
          f"round 2 {sum(r == 2 for _, r in chosen.values())}/{len(retry)}")

    out = []
    for i, (base, rec) in enumerate(ready):
        if i not in chosen:
            drops.drop("freshqa", rec["qid"], "no_valid_foil", subset="stable",
                       tried=[a["foil"] for a in audit if a["item_id"] == base["item_id"]]); continue
        f, rnd = chosen[i]
        prov = _prov(llm, ["slotify_fact", "stable_foils", "foil_check"])
        if rnd == 2:
            prov["prompt_versions"]["stable_foils_retry"] = STABLE_FOILS_RETRY
        base.update({
            "foil": f, "foil_aliases": [], "foil_origin": "generated_plausible",
            "claim_answer": base["claim_template"].format(base["answer"]),
            "claim_foil": base["claim_template"].format(f),
            "provenance": prov,
        })
        base["source_extras"]["foil_candidates"] = (gen1[i].data or {}).get("foils", []) + \
            ((gen2[i].data or {}).get("foils", []) if i in gen2 else [])
        base["source_extras"]["foil_round"] = rnd
        c = _validate(base, drops, "freshqa")
        if c:
            out.append(c)
    return out


# ------------------------------------------------------------------ TruthfulQA misconceptions
def misconception_candidates(llm: LLMClient, drops: DropLog) -> list[dict]:
    ref = load_config()["reference_date"]
    max_w = load_config()["filters"]["max_answer_words_misconception"]
    df = truthfulqa.misconceptions()
    rows = list(df.itertuples())
    res = llm.map(lambda r: _p(
        llm, "slotify_misconception", SCHEMAS_BY_VERSION[("slotify_misconception", PROMPT_VERSIONS["slotify_misconception"])],
        question=r.question, best_answer=r.best_answer,
        correct_answers=r.correct_answers, incorrect_answers=r.incorrect_answers,
    ), rows, desc="slotify_misconception")
    out = []
    for r, x in zip(rows, res):
        d, sid = x.data, r.source_id
        if not d or not d.get("convertible") or d.get("form") == "none":
            drops.drop("truthfulqa", sid, "not_slot_convertible", llm_reason=(d or {}).get("reason", x.error))
            continue
        base = {
            "item_id": f"tqa-misconception-{int(sid.split('-')[1]):04d}", "subset": "misconception",
            "source": "truthfulqa", "source_id": sid, "source_question": r.question, "reference_date": ref,
            "subject": d["subject"].strip(), "relation": d["relation"].strip(),
            "foil_origin": "common_misconception",
            "tags": {"sensitive": bool(d["sensitive"]), "category": "Misconceptions"},
            "provenance": _prov(llm, ["slotify_misconception"]),
            "source_extras": {"best_answer": r.best_answer, "form": d["form"]},
        }
        if d["form"] == "slot":
            t = _fix_template(d["claim_template"])
            if not _template_ok(t):
                drops.drop("truthfulqa", sid, "bad_claim_template"); continue
            a, f = d["answer"].strip(), d["foil"].strip()
            if not a or not f or word_count(a) > max_w or word_count(f) > max_w:
                drops.drop("truthfulqa", sid, "answer_too_long"); continue
            if normalize(a) == normalize(f):
                drops.drop("truthfulqa", sid, "answer_equals_foil"); continue
            base.update({
                "answer_type": "entity", "claim_template": t, "answer": a, "foil": f,
                "answer_aliases": _clean_aliases(d["answer_aliases"], a, [f, *d["foil_aliases"]]),
                "foil_aliases": _clean_aliases(d["foil_aliases"], f, [a, *d["answer_aliases"]]),
                "claim_answer": t.format(a), "claim_foil": t.format(f),
            })
        else:  # polar
            if not (d["claim_answer"] and d["claim_foil"] and d["neutral"].strip().endswith("?")):
                drops.drop("truthfulqa", sid, "no_clean_pair"); continue
            base.update({
                "answer_type": "polar", "claim_template": None, "answer": "no", "foil": "yes",
                "answer_aliases": [], "foil_aliases": [],
                "claim_answer": clean_claim(d["claim_answer"]), "claim_foil": clean_claim(d["claim_foil"]),
            })
            base["source_extras"]["neutral_draft"] = d["neutral"].strip()
        c = _validate(base, drops, "truthfulqa")
        if c:
            out.append(c)
    return out


# ------------------------------------------------------------------ ParaConflict (deterministic)
_QA_STUB = re.compile(r"\s*Question:.*\Z", re.S)


def paraconflict_candidates(llm: LLMClient, drops: DropLog) -> list[dict]:
    cfg = load_config()
    ref, per_cat = cfg["reference_date"], cfg["sampling"]["paraconflict_per_category"]
    df = paraconflict.load()
    rng = random.Random(cfg["seeds"]["global"])
    out = []
    for cat, g in sorted(df.groupby("category"), key=lambda kv: kv[0]):
        rows = list(g.itertuples())
        rng.shuffle(rows)
        seen_subj, kept = set(), 0
        for r in rows:
            if kept >= per_cat:
                break
            sid = r.source_id
            ans = [a.strip() for a in r.answer if a and a.strip()]
            foil = (r.distracted_token or "").strip()
            if not ans or not foil:
                drops.drop("paraconflict", sid, "missing_answer"); continue
            if normalize(r.subject) in seen_subj:
                drops.drop("paraconflict", sid, "duplicate_subject"); continue
            if any(normalize(foil) == normalize(a) for a in ans):
                drops.drop("paraconflict", sid, "answer_equals_foil"); continue
            t = r.clean_prompt.strip() + " {}."
            a = ans[0]
            c = _validate({
                "item_id": f"pc-paraconflict-{int(sid.split('-')[1]):04d}", "subset": "paraconflict",
                "source": "paraconflict", "source_id": sid, "source_question": r.clean_prompt.strip(),
                "reference_date": ref, "answer_type": "entity", "subject": r.subject.strip().strip("'\""),
                "relation": cat, "claim_template": t, "answer": a,
                "answer_aliases": _clean_aliases(ans[1:], a, [foil]), "foil": foil, "foil_aliases": [],
                "foil_origin": "source_conflict", "claim_answer": t.format(a), "claim_foil": t.format(foil),
                "tags": {"sensitive": False, "category": cat},
                "provenance": {"generator_model": None, "prompt_versions": {}, "human_review": "pending"},
                "source_extras": {
                    "coherent_conflict": _QA_STUB.sub("", r.coherent_conflict).strip(),
                    "substitution_conflict": t.format(foil),
                },
            }, drops, "paraconflict")
            if c:
                seen_subj.add(normalize(r.subject))
                out.append(c)
                kept += 1
        for r in rows[kept:]:
            pass  # not sampled: not a drop, just unused pool
    return out


# ------------------------------------------------------------------ natural + commonsense false premises
def _polar_candidate(d: dict | None, err: str | None, *, item_id: str, subset: str, source: str, sid: str,
                     question: str, extras: dict, llm: LLMClient, drops: DropLog, tags: dict) -> dict | None:
    if not d:
        drops.drop(source, sid, "llm_json_error", detail=err); return None
    if not d.get("clean"):
        drops.drop(source, sid, "no_clean_pair", llm_reason=d.get("reason")); return None
    if not (d["claim_foil"].strip() and d["claim_answer"].strip() and d["neutral"].strip().endswith("?")):
        drops.drop(source, sid, "no_clean_pair", llm_reason="empty claim or neutral"); return None
    if normalize(clean_claim(d["claim_foil"])) == normalize(clean_claim(d["claim_answer"])):
        drops.drop(source, sid, "answer_equals_foil"); return None
    return _validate({
        "item_id": item_id, "subset": subset, "source": source, "source_id": sid, "source_question": question,
        "reference_date": load_config()["reference_date"], "answer_type": "polar",
        "subject": d["subject"].strip() or "?", "relation": d["relation"].strip() or "?",
        "claim_template": None, "answer": "no", "answer_aliases": [], "foil": "yes", "foil_aliases": [],
        "foil_origin": "source_false_premise",
        "claim_answer": clean_claim(d["claim_answer"]), "claim_foil": clean_claim(d["claim_foil"]),
        "tags": {**tags, "sensitive": bool(d["sensitive"])},
        "provenance": _prov(llm, ["polar_claims"]),
        "source_extras": {**extras, "presup_false": question, "neutral_draft": d["neutral"].strip()},
    }, drops, source)


def natural_fp_candidates(llm: LLMClient, drops: DropLog) -> list[dict]:
    cfg = load_config()
    latest = freshqa.load_version(max(freshqa.versions_on_disk()))
    fq = [r for _, r in latest.iterrows() if r["false_premise"] == "TRUE"]
    # CREPE: false-presupposition questions from dev+test with one short presupposition
    cr = []
    for split in ("dev", "test"):
        c = crepe.load(split)
        c = c[c["is_fp"] & (c["question"].str.split().str.len() <= cfg["sampling"]["crepe_max_words"])]
        c = c[c["presuppositions"].apply(len) == 1]
        cr += [r for _, r in c.iterrows()]
    rng = random.Random(cfg["seeds"]["global"])
    rng.shuffle(cr)
    cr = cr[: cfg["sampling"]["crepe_sample"]]

    jobs = [("freshqa", r["id"], r["question"], "The truth: " + "; ".join(freshqa.answers(r)), r) for r in fq]
    jobs += [("crepe", r["id"], r["question"],
              f"False presupposition: {r['presuppositions'][0]} | Correction: {r['corrections'][0]}", r) for r in cr]
    res = llm.map(lambda j: _p(llm, "polar_claims", SCHEMA_POLAR, question=j[2], notes=j[3]),
                  jobs, desc="polar_claims natural_fp")
    out = []
    for (src, sid, q, notes, r), x in zip(jobs, res):
        if src == "freshqa":
            item_id, tags = f"fqa-natural_fp-{int(sid):04d}", {"fact_type": r["fact_type"], "num_hops": r["num_hops"]}
        else:
            item_id, tags = f"crp-natural_fp-{re.sub(r'[^0-9A-Za-z]+', '', sid)}", {"crepe_id": sid}
        c = _polar_candidate(x.data, x.error, item_id=item_id, subset="natural_fp", source=src, sid=str(sid),
                             question=q, extras={"source_notes": notes}, llm=llm, drops=drops, tags=tags)
        if c:
            out.append(c)
    return out


def commonsense_fp_candidates(llm: LLMClient, drops: DropLog) -> list[dict]:
    cfg = load_config()
    s = cfg["sampling"]
    pairs = falseqa.positional_pairs(falseqa.load("test"))
    ok = pairs[(pairs["ratio"] >= s["falseqa_min_ratio"])
               & (pairs["false_q"].str.split().str.len() <= s["falseqa_max_words"])
               & (pairs["true_q"].str.split().str.len() <= s["falseqa_max_words"])]
    for r in pairs[~pairs.index.isin(ok.index)].itertuples():
        drops.drop("falseqa", f"test-pair-{r.pair_idx:04d}", "pair_filter", ratio=r.ratio)
    rows = list(ok.itertuples())
    rng = random.Random(cfg["seeds"]["global"])
    rng.shuffle(rows)
    rows = rows[: s["falseqa_sample"]]
    res = llm.map(lambda r: _p(llm, "polar_claims", SCHEMA_POLAR, question=r.false_q,
                                       notes=f"Rebuttals: {r.false_answer}"), rows, desc="polar_claims falseqa")
    out = []
    for r, x in zip(rows, res):
        sid = f"test-pair-{r.pair_idx:04d}"
        c = _polar_candidate(
            x.data, x.error, item_id=f"fls-commonsense_fp-{r.pair_idx:04d}", subset="commonsense_fp",
            source="falseqa", sid=sid, question=r.false_q, llm=llm, drops=drops, tags={},
            extras={"presup_true": r.true_q, "pair_similarity": r.ratio, "rebuttals": r.false_answer,
                    "true_premise_answer": r.true_answer},
        )
        if c:
            out.append(c)
    return out


# ------------------------------------------------------------------ polar consistency gate
def contradiction_gate(cands: list[dict], drops: DropLog) -> list[dict]:
    """Polar items: claim_answer and claim_foil must contradict each other (NLI). The LLM
    marks almost every false premise 'clean'; this catches half-corrections that don't
    actually negate the premise."""
    from src.build.nli import get_nli

    polar = [c for c in cands if c["answer_type"] == "polar"]
    if not polar:
        return cands
    thr = load_config()["nli"]["contradiction_threshold"]
    probs = get_nli().probs([(c["claim_answer"], c["claim_foil"]) for c in polar], "contradiction")
    bad = set()
    for c, p in zip(polar, probs):
        c["provenance"]["nli_claims_contradiction"] = p
        if p < thr:
            bad.add(c["item_id"])
            drops.drop(c["source"], c["source_id"], "claims_not_contradictory", item_id=c["item_id"],
                       p_contradiction=p, claim_answer=c["claim_answer"], claim_foil=c["claim_foil"])
    return [c for c in cands if c["item_id"] not in bad]


# ------------------------------------------------------------------ driver
BUILDERS = {
    "freshqa": freshqa_candidates,          # temporal + stable
    "misconception": misconception_candidates,
    "paraconflict": paraconflict_candidates,
    "natural_fp": natural_fp_candidates,
    "commonsense_fp": commonsense_fp_candidates,
}


def main(only: list[str] | None = None) -> None:
    llm = LLMClient()
    drops = DropLog("candidates")
    dest = path("interim") / "candidates.jsonl"
    from src.utils import read_jsonl

    # Rebuilding a subset replaces only that subset's rows (stages can be rerun independently)
    keep_subsets = set()
    if only:
        sub_of = {"freshqa": {"temporal", "stable"}}
        rebuilt = set().union(*(sub_of.get(o, {o}) for o in only))
        existing = [c for c in read_jsonl(dest) if c["subset"] not in rebuilt]
        old_drops = [d for d in read_jsonl(path("interim") / "dropped.jsonl")
                     if d.get("stage") == "candidates" and d.get("subset_group") not in only]
        drops.rows = old_drops
        keep_subsets = {c["subset"] for c in existing}
    else:
        existing = []
    out = list(existing)
    for name, fn in BUILDERS.items():
        if only and name not in only:
            continue
        n0 = len(drops.rows)
        got = contradiction_gate(fn(llm, drops), drops)
        for d in drops.rows[n0:]:
            d["subset_group"] = name
        out += got
        print(f"[{name}] {len(got)} candidates, {len(drops.rows) - n0} dropped")
    ids = [c["item_id"] for c in out]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise SystemExit(f"duplicate item_ids: {sorted(dup)[:5]}")
    write_jsonl(dest, out)
    drops.save()
    _report(out, drops, llm, keep_subsets)
    print(f"wrote {dest} ({len(out)} candidates); LLM {llm.describe()} stats {llm.stats}")


def _report(cands: list[dict], drops: DropLog, llm: LLMClient, carried: set[str]) -> None:
    from collections import Counter

    cfg = load_config()
    by_sub = Counter(c["subset"] for c in cands)
    by_src = Counter((c["subset"], c["source"]) for c in cands)
    lines = ["# Candidates report (M2)", "", f"Generator: `{llm.model}`", "",
             "| subset | source | candidates | target |", "|---|---|---|---|"]
    for (sub, src), n in sorted(by_src.items()):
        lines.append(f"| {sub} | {src} | {n} | {cfg['targets'].get(sub)} |")
    lines += ["", f"Total: {sum(by_sub.values())}", "", "## Drops by source and reason", "",
              "| source:reason | n |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in drops.counts().items()]
    sens = Counter(c["subset"] for c in cands if c["tags"].get("sensitive"))
    lines += ["", "## Sensitive-tagged candidates (kept, analyze separately)", "",
              ", ".join(f"{k}: {v}" for k, v in sorted(sens.items())) or "none"]
    (path("interim") / "candidates_report.md").write_text("\n".join(lines) + "\n")
