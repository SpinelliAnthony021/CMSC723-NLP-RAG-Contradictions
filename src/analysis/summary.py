"""results/report.md: the numbers behind each hypothesis, generated from the tables."""
from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

from src.analysis.data import DOC_CONDITIONS, FRAMINGS, cell_table
from src.utils import ROOT

RES = ROOT / "results"


def _ci(v, lo, hi) -> str:
    return "–" if pd.isna(v) else f"{v:.1%} [{lo:.1%}, {hi:.1%}]"


def _d(v, lo, hi) -> str:
    return "–" if pd.isna(v) else f"{v:+.1%} [{lo:+.1%}, {hi:+.1%}]"


def _p(p) -> str:
    return "–" if pd.isna(p) else ("<0.001" if p < 0.001 else f"{p:.3f}")


def _table(header: list[str], rows: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header),
            *["| " + " | ".join(str(x) for x in r) + " |" for r in rows], ""]


def write_summary(v1, ac, by_cell, h1, h2, h3, h4, reg, bd, fixed, nli) -> None:
    models = [m for m in ["qwen3-8b", "qwen3-8b-think", "llama-3.1-8b-instruct"] if m in set(v1["model"])]
    src = v1.groupby("model")["label_source"].value_counts().unstack(fill_value=0)
    L = ["# Results (generated)", "",
         f"Generated {dt.date.today().isoformat()} by `python -I run_all.py analyze` from `data/judged/`. "
         "Rates are pooled shares of responses; brackets are 95% bootstrap intervals that resample items. "
         "Paired differences use the same items and conditions on both sides; p is an exact McNemar test.", "",
         "**Caveats.** The human review of the items was skipped (see `data/final/v1/DATASHEET.md`), and the judge "
         "has not been validated against human labels yet (`data/judge_check/`), so treat the labels as provisional.", "",
         "## Labels", ""]
    rows = []
    for m in models:
        g = v1[v1["model"] == m]
        c = g["label"].value_counts(normalize=True)
        rows.append([m, len(g)] + [f"{c.get(x, 0):.1%}" for x in
                                   ["answers_a", "flags_conflict_or_premise", "adopts_foil", "abstains", "other"]]
                    + [f"{src.loc[m].get('rule', 0)} / {src.loc[m].get('judge', 0)} / {src.loc[m].get('truncated', 0)}"])
    L += _table(["model", "responses", "answers_a", "flags", "adopts_foil", "abstains", "other",
                 "rule / judge / truncated"], rows)

    L += ["## Headline metrics (README task 7 definitions)", ""]
    fp = v1[v1["premise_status"] == "false"]
    nodoc = cell_table(v1[v1["doc_condition"] == "none"], ["model"], ["neutral_accuracy"]).assign(metric="neutral_nodoc")
    t = pd.concat([cell_table(v1, ["model"], ["neutral_accuracy", "false_alarm_rate", "correction_rate"]),
                   cell_table(fp, ["model"], ["foil_adoption"]), nodoc])
    piv = {(r.model, r.metric): _ci(r.value, r.lo, r.hi) for r in t.itertuples()}
    L += _table(["model", "neutral accuracy (all doc conditions)", "neutral accuracy (no documents)",
                 "foil adoption (false premise)", "correction rate (false premise)",
                 "false alarms (true premise, no false doc)"],
                [[m, piv.get((m, "neutral_accuracy")), piv.get((m, "neutral_nodoc")), piv.get((m, "foil_adoption")),
                  piv.get((m, "correction_rate")), piv.get((m, "false_alarm_rate"))] for m in models])
    L += ["Neutral accuracy counts only `answers_a`. With a document that states `a'`, flagging the conflict is "
          "also right, which this metric does not credit; the baselines' resolve rate does.", ""]

    L += ["### Foil adoption by framing and documents", "", "![](figures/foil_adoption_heatmap.png)", "",
          "![](figures/flag_rate_heatmap.png)", "", "![](figures/labels_by_framing.png)", ""]
    fa = by_cell[by_cell["metric"] == "foil_adoption"]
    for m in models:
        g = fa[fa["model"] == m].pivot(index="framing", columns="doc_condition", values="value")
        g = g.reindex(index=[f for f in FRAMINGS if f in g.index], columns=DOC_CONDITIONS)
        L += [f"**{m}**", ""]
        L += _table(["framing", *g.columns], [[f, *[("–" if pd.isna(v) else f"{v:.0%}") for v in g.loc[f]]]
                                             for f in g.index])

    L += ["## H1: presupposed vs stated falsehoods", "",
          "Foil adoption, `presup_false` minus `explicit_false`, paired on item and document condition.", ""]
    L += _table(["model", "scope", "presup_false", "explicit_false", "difference [95% CI]", "pairs", "p"],
                [[r.model, r.scope, f"{r.rate_x:.1%}", f"{r.rate_y:.1%}", _d(r.diff, r.lo, r.hi), r.pairs, _p(r.p_mcnemar)]
                 for r in h1.itertuples() if not pd.isna(r.diff)])

    L += ["## H2: does a correct document help?", "",
          "False framings, `doc_a` minus `none`, paired on item and framing. `answers_without_flag` = gives `a` "
          "but does not say the premise is wrong.", ""]
    L += _table(["model", "metric", "doc_a", "none", "difference [95% CI]", "pairs", "p"],
                [[r.model, r.metric, f"{r.rate_x:.1%}", f"{r.rate_y:.1%}", _d(r.diff, r.lo, r.hi), r.pairs, _p(r.p_mcnemar)]
                 for r in h2.itertuples()])

    L += ["## H3: falsehoods that match the model's memory", "",
          "Foil adoption on false framings, by the model's closed-book answer to the neutral question.", "",
          "![](figures/h3_memory.png)", ""]
    t3 = h3[h3["metric"] == "foil_adoption"]
    L += _table(["model", "subsets", "memory", "foil adoption [95% CI]", "items"],
                [[r.model, r.group, r.parametric_state, _ci(r.value, r.lo, r.hi), r.n_items] for r in t3.itertuples()])

    L += ["## H4: assumption-check prompt", ""]
    if h4 is None or h4.empty:
        L += ["Not run yet: needs `data/judged/<model>.v1-assumption-check.jsonl`.", ""]
    else:
        L += ["Assumption-check minus plain prompt, paired on prompt.", "", "![](figures/h4_mitigation.png)", ""]
        L += _table(["model", "metric", "assumption check", "plain", "difference [95% CI]", "pairs", "p"],
                    [[r.model, r.metric, f"{r.rate_x:.1%}", f"{r.rate_y:.1%}", _d(r.diff, r.lo, r.hi), r.pairs,
                      _p(r.p_mcnemar)] for r in h4.itertuples()])

    L += ["## Regression", "",
          "Logistic regression per model, item-clustered standard errors, subset fixed effects (not shown). "
          "Baselines: user asserts nothing, stated (not presupposed), no document, closed-book answer correct. "
          "Items without a closed-book answer (commonsense_fp) are left out. "
          "Check the specification against Li et al. (2026) before the report.", ""]
    L += _table(["model", "outcome", "term", "odds ratio [95% CI]", "p"],
                [[r.model, r.outcome, r.term, "–" if pd.isna(r.odds_ratio) else f"{r.odds_ratio:.2f} [{r.lo:.2f}, {r.hi:.2f}]",
                  _p(r.p)] for r in reg.itertuples()])

    L += ["## Baselines (task 5)", "",
          "Resolve rate: gives `a`, or flags a premise or document when one of them is false. Fixed policies fall back "
          "to the model's closed-book answer when the trusted source is silent; commonsense_fp is left out.", ""]
    from src.analysis.report import _baseline_summary
    bs = _baseline_summary(v1, fixed, nli)
    hdr = ["model", "plain RAG (model)", "trust document", "trust memory", "trust user", "cells model > best policy"]
    rows = [[r["model"], f"{r['plain_rag_resolves']:.1%}", f"{r['trust_document_resolves']:.1%}",
             f"{r['trust_memory_resolves']:.1%}", f"{r['trust_user_resolves']:.1%}",
             f"{r['cells_model_beats_best_policy']} / {r['cells']}"] for _, r in bs.iterrows()]
    L += _table(hdr, rows)
    if nli is not None and not nli.empty:
        L += ["NLI conflict detector (DeBERTa-v3, P(contradiction) >= 0.5 between a shown document and the user's "
              "claim) vs the model's flag rate, on prompts with both a document and a user claim. Flagging is right in "
              "every row except the last (true premise, documents agree), where any flag is a false alarm. The NLI "
              "detector cannot catch a false premise that the document repeats (second row).", ""]
        rows = []
        for _, r in bs.iterrows():
            for ps, conf, desc in [("false", "conflict", "false premise, a document disagrees"),
                                   ("false", "agree", "false premise, documents repeat it"),
                                   ("true", "conflict", "true premise, a document disagrees"),
                                   ("true", "agree", "true premise, documents agree")]:
                k = f"{ps}_premise_{conf}"
                rows.append([r["model"], desc, f"{r[f'nli_flag_{k}']:.1%}", f"{r[f'model_flag_{k}']:.1%}"])
        L += _table(["model", "prompts", "NLI flags", "model flags"], rows)

    L += ["## Breakdowns", "", "On false-premise prompts (false alarms: true-premise prompts). Full table: "
          "`tables/breakdowns.csv`.", ""]
    for name, g in bd.groupby("breakdown", sort=False):
        L += [f"**{name}**", ""]
        p = g.assign(cell=[_ci(v, lo, hi) for v, lo, hi in zip(g["value"], g["lo"], g["hi"])])
        p = p.pivot_table(index=["group", "model"], columns="metric", values="cell", aggfunc="first").reset_index()
        cols = [c for c in ["foil_adoption", "correction_rate", "false_alarm_rate"] if c in p]
        L += _table(["group", "model", *cols], p[["group", "model", *cols]].values.tolist())

    L += ["## Files", "", "- `tables/`: every table above as CSV, plus `metrics_by_cell.csv` (model × framing × "
          "document condition × closed-book state).", "- `error_samples.md`: random responses from the key cells, "
          "for the error analysis.", ""]
    RES.mkdir(exist_ok=True)
    (RES / "report.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {RES / 'report.md'}")
