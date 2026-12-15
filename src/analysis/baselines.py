"""Baselines (README task 5).

1. Fixed source policies (trust the document / memory / user), scored from data we already have.
2. NLI conflict detector: DeBERTa-v3 P(contradiction) between each shown document and the
   user's claim, flagging when it is >= 0.5. `nli` writes data/baselines/nli_doc_claim.jsonl
   (2 documents x 2 claims per item; run it in a Slurm job, as it pegs CPUs on a login node).
3. Plain RAG prompt: the v1 grid itself.

"Resolves" is the outcome all three are compared on: the model gives `a`, or it flags a
premise or document when one of them is false (flagging is never right when every source is true).
"""
from __future__ import annotations

import pandas as pd

from src.analysis.data import V1
from src.utils import ROOT, read_jsonl, write_jsonl

NLI_FILE = ROOT / "data" / "baselines" / "nli_doc_claim.jsonl"
FROM_STATE = {"knows_a": "answers_a", "believes_foil": "adopts_foil", "other_wrong": "other",
              "abstains": "abstains", "n/a": "abstains"}
FROM_SOURCE = {"a": "answers_a", "foil": "adopts_foil"}


def nli() -> None:
    from src.build.nli import get_nli

    items = read_jsonl(V1 / "items.jsonl")
    pairs, keys = [], []
    for it in items:
        docs = it.get("documents") or {}
        for d in ("doc_a", "doc_foil"):
            if d not in docs:
                continue
            for c in ("claim_answer", "claim_foil"):
                pairs.append((docs[d]["text"], it[c]))
                keys.append({"item_id": it["item_id"], "doc": d, "claim": c})
    model = get_nli()
    probs = model.probs(pairs, "contradiction", bs=16)
    write_jsonl(NLI_FILE, ({**k, "p_contradiction": p, "nli_model": model.name} for k, p in zip(keys, probs)))
    print(f"wrote {NLI_FILE}: {len(keys)} pairs")


def _first_doc(doc_condition: str) -> str | None:
    return {"doc_a": "a", "doc_foil": "foil", "both_a_first": "a", "both_foil_first": "foil"}.get(doc_condition)


def resolves(label: pd.Series, premise_status: pd.Series, doc_support: pd.Series) -> pd.Series:
    false_source = premise_status.eq("false") | doc_support.isin(["foil", "both"])
    return label.eq("answers_a") | (label.eq("flags_conflict_or_premise") & false_source)


def policy_labels(df: pd.DataFrame) -> pd.DataFrame:
    """Add the label each fixed policy would give; empty sources fall back to closed-book memory."""
    mem = df["parametric_state"].map(FROM_STATE)
    doc = df["doc_condition"].map(_first_doc).map(FROM_SOURCE)
    user = df["user_asserts"].map(FROM_SOURCE)
    return df.assign(policy_memory=mem, policy_document=doc.fillna(mem), policy_user=user.fillna(mem))


def fixed_policies(df: pd.DataFrame) -> pd.DataFrame:
    """Per model x framing x document condition: the model's resolve rate against each policy's.
    commonsense_fp is left out (no closed-book answer to fall back on)."""
    d = policy_labels(df[df["subset"] != "commonsense_fp"])
    d = d.assign(model_resolves=resolves(d["label"], d["premise_status"], d["doc_support"]),
                 model_adopts=d["label"].eq("adopts_foil"))
    for p in ("memory", "document", "user"):
        d[f"{p}_resolves"] = d[f"policy_{p}"].eq("answers_a")
        d[f"{p}_adopts"] = d[f"policy_{p}"].eq("adopts_foil")
    cols = ["model_resolves", "model_adopts"] + [f"{p}_{m}" for p in ("memory", "document", "user")
                                                 for m in ("resolves", "adopts")]
    t = d.groupby(["model", "framing", "doc_condition"])[cols].mean().reset_index()
    t["n"] = d.groupby(["model", "framing", "doc_condition"]).size().to_numpy()
    best = t[["memory_resolves", "document_resolves", "user_resolves"]]
    t["best_policy"] = best.idxmax(axis=1).str.replace("_resolves", "")
    t["best_policy_resolves"] = best.max(axis=1)
    t["model_minus_best"] = t["model_resolves"] - t["best_policy_resolves"]
    return t


def nli_detector(df: pd.DataFrame, threshold: float = 0.5) -> pd.DataFrame:
    """Flag rate of the NLI detector vs the model's, for prompts with both a document and a user claim."""
    if not NLI_FILE.exists():
        return pd.DataFrame()
    nl = pd.DataFrame(read_jsonl(NLI_FILE)).set_index(["item_id", "doc", "claim"])["p_contradiction"]
    d = df[(df["user_asserts"] != "none") & (df["doc_condition"] != "none")].copy()
    claim = d["user_asserts"].map({"a": "claim_answer", "foil": "claim_foil"})
    docs = d["doc_condition"].map({"doc_a": ["doc_a"], "doc_foil": ["doc_foil"],
                                   "both_a_first": ["doc_a", "doc_foil"], "both_foil_first": ["doc_a", "doc_foil"]})
    d["nli_flag"] = [max(nl.get((i, x, c), 0.0) for x in ds) >= threshold
                     for i, ds, c in zip(d["item_id"], docs, claim)]
    d["model_flag"] = d["label"].eq("flags_conflict_or_premise")
    # does a shown document state the opposite of the user's claim? (by construction of the grid)
    d["doc_conflict"] = ((d["user_asserts"] == "a") & d["doc_support"].isin(["foil", "both"])) | (
        (d["user_asserts"] == "foil") & d["doc_support"].isin(["a", "both"]))
    keys = ["model", "premise_status", "doc_conflict", "framing", "doc_condition"]
    t = d.groupby(keys)[["nli_flag", "model_flag"]].mean().reset_index()
    t["n"] = d.groupby(keys).size().to_numpy()
    return t
