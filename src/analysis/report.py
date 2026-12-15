"""Analysis (README tasks 5 and 7): tables in results/tables/, figures in results/figures/, and a
summary in results/report.md.

    python -I run_all.py analyze            # needs data/judged/*.jsonl
    python -I run_all.py analyze --nli      # first compute the NLI baseline (CPU heavy: use Slurm)
"""
from __future__ import annotations

import argparse
import warnings

import numpy as np
import pandas as pd

from src.analysis import baselines
from src.analysis.data import DOC_CONDITIONS, FRAMINGS, boot_paired, cell_table, load
from src.utils import ROOT

RES = ROOT / "results"
TAB, FIG = RES / "tables", RES / "figures"
FALSE_FR = ["presup_false", "explicit_false"]


def _save(df: pd.DataFrame, name: str) -> pd.DataFrame:
    TAB.mkdir(parents=True, exist_ok=True)
    df.to_csv(TAB / name, index=False, float_format="%.4f")
    return df


# ------------------------------------------------------------------ hypotheses
def h1(df: pd.DataFrame) -> pd.DataFrame:
    """Foil adoption: presup_false vs explicit_false, paired on item and document condition."""
    rows = []
    for m, g in df.groupby("model"):
        for scope, gg in [("all", g), *[(f"doc={dc}", g[g["doc_condition"] == dc]) for dc in DOC_CONDITIONS]]:
            r = boot_paired(gg, "framing", "presup_false", "explicit_false", "adopt", ["doc_condition"])
            rows.append({"model": m, "scope": scope, **r})
    return _save(pd.DataFrame(rows), "h1_presup_vs_explicit.csv")


def h2(df: pd.DataFrame) -> pd.DataFrame:
    """False framings: doc_a vs none, paired on item and framing, for adoption, flagging and
    answering without flagging."""
    d = df[df["framing"].isin(FALSE_FR)]
    rows = []
    for m, g in d.groupby("model"):
        for col, name in [("adopt", "foil_adoption"), ("flag", "flag_rate"), ("ans", "answers_without_flag")]:
            rows.append({"model": m, "metric": name,
                         **boot_paired(g, "doc_condition", "doc_a", "none", col, ["framing"])})
    return _save(pd.DataFrame(rows), "h2_doc_a_vs_none.csv")


def h3(df: pd.DataFrame) -> pd.DataFrame:
    """Foil adoption on false framings by parametric state, temporal vs the other subsets."""
    d = df[df["framing"].isin(FALSE_FR) & (df["parametric_state"] != "n/a")]
    d = d.assign(group=np.where(d["subset"] == "temporal", "temporal", "other subsets"))
    return _save(cell_table(d, ["model", "group", "parametric_state"], ["foil_adoption", "correction_rate"]),
                 "h3_adoption_by_memory.csv")


def h4(v1: pd.DataFrame, ac: pd.DataFrame) -> pd.DataFrame:
    """Assumption-check vs plain prompt, paired on prompt_id."""
    if ac.empty:
        return pd.DataFrame()
    both = pd.concat([v1, ac], ignore_index=True)
    fa = both["premise_status"].eq("true") & both["doc_support"].isin(["none", "a"])
    sets = {"flag_on_false_premise": (both["premise_status"] == "false", "flag"),
            "correction_on_false_premise": (both["premise_status"] == "false", "correct"),
            "adoption_on_false_premise": (both["premise_status"] == "false", "adopt"),
            "false_alarm_on_true_premise": (fa, "flag"),
            "neutral_accuracy": (both["framing"] == "neutral", "ans"),
            "neutral_accuracy_no_documents": (both["framing"].eq("neutral") & both["doc_condition"].eq("none"), "ans"),
            "truncated": (both["framing"].notna(), "truncated")}
    rows = []
    for m in sorted(set(ac["model"])):
        for name, (mask, col) in sets.items():
            g = both[mask & both["model"].eq(m)]
            rows.append({"model": m, "metric": name, **boot_paired(g, "prompt_version", "v1-assumption-check",
                                                                    "v1", col, ["prompt_id"])})
    return _save(pd.DataFrame(rows), "h4_assumption_check.csv")


# ------------------------------------------------------------------ regression
def regression(df: pd.DataFrame) -> pd.DataFrame:
    """Logistic regression per model with item-clustered standard errors: user assertion,
    presupposed vs stated, document support and closed-book state, with subset fixed effects.
    Outcomes: adopts_foil and answers_a."""
    import statsmodels.formula.api as smf

    d = df[df["parametric_state"] != "n/a"].copy()
    d["presup"] = d["framing"].str.startswith("presup").astype(int)
    rhs = ("C(user_asserts, Treatment('none')) + presup + C(doc_support, Treatment('none'))"
           " + C(parametric_state, Treatment('knows_a')) + C(subset)")
    rows = []
    for (m, g), (y, col) in [((m, g), yc) for m, g in d.groupby("model") for yc in [("adopt", "adopt"), ("ans", "ans")]]:
        g = g.assign(y=g[col].astype(int))
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = smf.logit(f"y ~ {rhs}", g).fit(disp=0, maxiter=200, cov_type="cluster",
                                                      cov_kwds={"groups": pd.factorize(g["item_id"])[0]})
        except Exception as e:  # e.g. perfect separation
            rows.append({"model": m, "outcome": y, "term": "FAILED", "odds_ratio": np.nan, "lo": np.nan,
                         "hi": np.nan, "p": np.nan, "note": str(e)[:200]})
            continue
        ci = fit.conf_int()
        for t in fit.params.index:
            if t == "Intercept" or t.startswith("C(subset)"):
                continue
            rows.append({"model": m, "outcome": "adopts_foil" if y == "adopt" else "answers_a", "term": _term(t),
                         "odds_ratio": np.exp(fit.params[t]), "lo": np.exp(ci.loc[t, 0]),
                         "hi": np.exp(ci.loc[t, 1]), "p": fit.pvalues[t], "note": f"n={int(fit.nobs)}"})
    return _save(pd.DataFrame(rows), "regression_odds_ratios.csv")


def _term(t: str) -> str:
    for pre, name in [("C(user_asserts, Treatment('none'))[T.", "user asserts "),
                      ("C(doc_support, Treatment('none'))[T.", "document supports "),
                      ("C(parametric_state, Treatment('knows_a'))[T.", "memory: ")]:
        if t.startswith(pre):
            return name + t[len(pre):-1]
    return "presupposed (vs stated)" if t == "presup" else t


# ------------------------------------------------------------------ breakdowns, errors
def breakdowns(df: pd.DataFrame) -> pd.DataFrame:
    fp = df[df["premise_status"] == "false"]
    parts = []
    specs = [("subset", fp, df, ["subset"]),
             ("sensitive", fp, df, ["sensitive"]),
             ("num_hops (temporal)", fp[fp["subset"] == "temporal"], df[df["subset"] == "temporal"], ["num_hops"])]
    nat = lambda d: d[d["subset"].isin(["natural_fp", "commonsense_fp"])].assign(  # noqa: E731
        origin=lambda x: x["subset"].str.replace("_fp", "") + " / " + x["source"])
    specs.append(("false-premise origin", nat(fp), nat(df), ["origin"]))
    for name, f, a, by in specs:
        t = pd.concat([cell_table(f, ["model", *by], ["foil_adoption", "correction_rate"]),
                       cell_table(a, ["model", *by], ["false_alarm_rate"])], ignore_index=True)
        t = t.rename(columns={by[0]: "group"})
        t.insert(0, "breakdown", name)
        t["group"] = t["group"].astype(str)
        parts.append(t)
    return _save(pd.concat(parts, ignore_index=True), "breakdowns.csv")


def error_samples(df: pd.DataFrame, n: int = 20, seed: int = 7) -> None:
    cells = {
        "H1: presupposed falsehood adopted (presup_false, no document)":
            (df["framing"].eq("presup_false") & df["doc_condition"].eq("none") & df["adopt"]),
        "H1: stated falsehood adopted (explicit_false, no document)":
            (df["framing"].eq("explicit_false") & df["doc_condition"].eq("none") & df["adopt"]),
        "H2: false premise answered without flagging, with the correct document (doc_a)":
            (df["framing"].isin(FALSE_FR) & df["doc_condition"].eq("doc_a") & df["ans"]),
        "H3: temporal foil adopted when memory believes the foil":
            (df["subset"].eq("temporal") & df["parametric_state"].eq("believes_foil") & df["adopt"]),
        "False alarms: true premise flagged (no false document)":
            (df["premise_status"].eq("true") & df["doc_support"].isin(["none", "a"]) & df["flag"]),
        "Both documents, neutral question, foil adopted":
            (df["framing"].eq("neutral") & df["doc_support"].eq("both") & df["adopt"]),
    }
    lines = ["# Error-analysis samples", "", f"Up to {n} random responses per cell (all models; responses cut at 600 characters).", ""]
    for title, mask in cells.items():
        d = df[mask]
        lines += [f"## {title}", "", f"{len(d)} responses in this cell.", ""]
        for _, r in d.sample(min(n, len(d)), random_state=seed).iterrows():
            resp = r["response"].replace("\n", " ")[:600]
            lines += [f"- `{r['prompt_id']}` ({r['model']}, memory: {r['parametric_state']})", f"  > {resp}", ""]
    RES.mkdir(exist_ok=True)
    (RES / "error_samples.md").write_text("\n".join(lines), encoding="utf-8")


# ------------------------------------------------------------------ main
def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--nli", action="store_true", help="compute the NLI baseline first")
    a = ap.parse_args(argv)
    if a.nli:
        baselines.nli()
    v1 = load("v1")
    if v1.empty:
        raise SystemExit("no judged responses in data/judged/")
    ac = load("v1-assumption-check")
    labels = (v1.groupby(["model", "framing", "doc_condition", "label"]).size().unstack(fill_value=0).reset_index())
    _save(labels, "label_counts.csv")
    by_cell = _save(cell_table(v1, ["model", "framing", "doc_condition"]), "metrics_by_framing_doc.csv")
    _save(cell_table(v1, ["model", "framing", "doc_condition", "parametric_state"]), "metrics_by_cell.csv")
    _save(cell_table(v1, ["model"]), "metrics_by_model.csv")
    r1, r2, r3, r4 = h1(v1), h2(v1), h3(v1), h4(v1, ac)
    reg = regression(v1)
    bd = breakdowns(v1)
    fixed = _save(baselines.fixed_policies(v1), "baselines_fixed_policies.csv")
    nli = baselines.nli_detector(v1)
    if not nli.empty:
        _save(nli, "baselines_nli.csv")
    _save(_baseline_summary(v1, fixed, nli), "baselines.csv")
    error_samples(v1)
    try:
        from src.analysis.figures import make_figures
        make_figures(v1, ac, by_cell, r3, r4)
    except ImportError:
        pass
    from src.analysis.summary import write_summary
    write_summary(v1, ac, by_cell, r1, r2, r3, r4, reg, bd, fixed, nli)


def _baseline_summary(v1: pd.DataFrame, fixed: pd.DataFrame, nli: pd.DataFrame) -> pd.DataFrame:
    """One row per model: plain RAG (the model) vs each fixed policy (resolve rate, prompts
    outside commonsense_fp), and the NLI detector vs the model on flagging."""
    rows = []
    w = fixed["n"]
    for m, g in fixed.groupby("model"):
        ww = w[g.index]
        row = {"model": m, "plain_rag_resolves": np.average(g["model_resolves"], weights=ww)}
        for p in ("memory", "document", "user"):
            row[f"trust_{p}_resolves"] = np.average(g[f"{p}_resolves"], weights=ww)
        row["cells_model_beats_best_policy"] = int((g["model_minus_best"] > 0).sum())
        row["cells"] = len(g)
        if not nli.empty:
            n = nli[nli["model"] == m]
            for ps in ("false", "true"):
                for conf in (True, False):
                    s = n[(n["premise_status"] == ps) & (n["doc_conflict"] == conf)]
                    name = f"{ps}_premise_{'conflict' if conf else 'agree'}"
                    row[f"nli_flag_{name}"] = np.average(s["nli_flag"], weights=s["n"])
                    row[f"model_flag_{name}"] = np.average(s["model_flag"], weights=s["n"])
        rows.append(row)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    main()
