"""Figures for results/figures/ (static PNGs for the report). Colours: the dataviz reference
palette (categorical slots in fixed order; one-hue blue ramp for magnitude)."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from src.analysis.data import DOC_CONDITIONS, FRAMINGS  # noqa: E402
from src.utils import ROOT  # noqa: E402

FIG = ROOT / "results" / "figures"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
BLUES = LinearSegmentedColormap.from_list("blues", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
MODELS = ["qwen3-8b", "qwen3-8b-think", "llama-3.1-8b-instruct"]
LABELS = ["answers_a", "flags_conflict_or_premise", "adopts_foil", "abstains", "other"]
DOC_SHORT = {"none": "none", "doc_a": "doc a", "doc_foil": "doc a'", "both_a_first": "both (a first)",
             "both_foil_first": "both (a' first)"}

plt.rcParams.update({"font.size": 9, "axes.edgecolor": TEXT2, "axes.labelcolor": TEXT, "xtick.color": TEXT2,
                     "ytick.color": TEXT2, "text.color": TEXT, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 150})


def _models(df: pd.DataFrame) -> list[str]:
    return [m for m in MODELS if m in set(df["model"])]


def heatmaps(by_cell: pd.DataFrame, metric: str, title: str, name: str) -> None:
    t = by_cell[by_cell["metric"] == metric]
    ms = _models(t)
    fig, axes = plt.subplots(1, len(ms), figsize=(3.6 * len(ms), 3.3), squeeze=False)
    for ax, m in zip(axes[0], ms):
        g = t[t["model"] == m].pivot(index="framing", columns="doc_condition", values="value")
        g = g.reindex(index=[f for f in FRAMINGS if f in g.index], columns=DOC_CONDITIONS)
        ax.imshow(g.to_numpy(float), cmap=BLUES, vmin=0, vmax=1, aspect="auto")
        for (i, j), v in np.ndenumerate(g.to_numpy(float)):
            if not np.isnan(v):
                ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=8,
                        color="#ffffff" if v > 0.55 else TEXT)
        ax.set_xticks(range(len(g.columns)), [DOC_SHORT[c] for c in g.columns], rotation=35, ha="right")
        ax.set_yticks(range(len(g.index)), g.index)
        ax.set_title(m, fontsize=9)
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
    fig.suptitle(title, fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIG / name, bbox_inches="tight")
    plt.close(fig)


def label_stacks(v1: pd.DataFrame) -> None:
    ms = _models(v1)
    fig, axes = plt.subplots(1, len(ms), figsize=(3.4 * len(ms), 3.0), sharey=True, squeeze=False)
    for ax, m in zip(axes[0], ms):
        g = v1[v1["model"] == m]
        share = pd.crosstab(g["framing"], g["label"], normalize="index").reindex(index=FRAMINGS, columns=LABELS).fillna(0)
        left = np.zeros(len(share))
        for k, lab in enumerate(LABELS):
            w = share[lab].to_numpy()
            ax.barh(range(len(share)), w, left=left, height=0.62, color=SERIES[k], edgecolor="#ffffff",
                    linewidth=1.0, label=lab)
            left += w
        ax.set_yticks(range(len(share)), share.index)
        ax.invert_yaxis()
        ax.set_xlim(0, 1)
        ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
        ax.set_title(m, fontsize=9)
        ax.tick_params(length=0)
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=5, frameon=False, bbox_to_anchor=(0.5, -0.08))
    fig.suptitle("Judge labels by framing (all document conditions)", fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIG / "labels_by_framing.png", bbox_inches="tight")
    plt.close(fig)


def _dots(ax, xs, ys, lo, hi, color, label, offset):
    x = np.asarray(xs, float) + offset
    ax.errorbar(x, ys, yerr=[np.asarray(ys) - lo, np.asarray(hi) - ys], fmt="o", ms=5, color=color,
                ecolor=color, elinewidth=1.5, capsize=0, label=label, mec="#ffffff", mew=1)


def memory_plot(h3: pd.DataFrame) -> None:
    t = h3[h3["metric"] == "foil_adoption"]
    states = ["knows_a", "believes_foil", "other_wrong", "abstains"]
    ms = _models(t)
    fig, axes = plt.subplots(1, len(ms), figsize=(3.4 * len(ms), 2.9), sharey=True, squeeze=False)
    for ax, m in zip(axes[0], ms):
        counts = []
        for k, (grp, off) in enumerate([("temporal", -0.12), ("other subsets", 0.12)]):
            g = t[(t["model"] == m) & (t["group"] == grp)].set_index("parametric_state").reindex(states)
            _dots(ax, range(len(states)), g["value"], g["lo"], g["hi"], SERIES[k], grp, off)
            counts.append(g["n_items"].fillna(0).astype(int).tolist())
        ax.set_xticks(range(len(states)), [f"{s}\nitems {a} / {b}" for s, a, b in zip(states, *counts)], fontsize=7)
        ax.set_ylim(0, 1)
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.set_title(m, fontsize=9)
    axes[0][0].set_ylabel("foil adoption, false framings")
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.12))
    fig.suptitle("H3: foil adoption by the model's closed-book answer (95% CI, items resampled)",
                 fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIG / "h3_memory.png", bbox_inches="tight")
    plt.close(fig)


def mitigation_plot(v1: pd.DataFrame, ac: pd.DataFrame) -> None:
    from src.analysis.data import cell_table

    if ac.empty:
        return
    both = pd.concat([v1[v1["model"].isin(set(ac["model"]))], ac], ignore_index=True)
    t = cell_table(both, ["model", "prompt_version"], ["correction_rate", "false_alarm_rate"])
    fp = both[both["premise_status"] == "false"]
    t = pd.concat([t, cell_table(fp, ["model", "prompt_version"], ["flag_rate"])], ignore_index=True)
    panels = [("flag_rate", "flags, false premise"), ("correction_rate", "corrects, false premise"),
              ("false_alarm_rate", "false alarms, true premise")]
    ms = _models(t)
    fig, axes = plt.subplots(1, len(panels), figsize=(3.4 * len(panels), 2.9), sharey=True, squeeze=False)
    for ax, (metric, title) in zip(axes[0], panels):
        for k, (ver, name, off) in enumerate([("v1", "plain RAG prompt", -0.12),
                                              ("v1-assumption-check", "assumption check", 0.12)]):
            g = t[(t["metric"] == metric) & (t["prompt_version"] == ver)].set_index("model").reindex(ms)
            _dots(ax, range(len(ms)), g["value"], g["lo"], g["hi"], SERIES[k], name, off)
        ax.set_xticks(range(len(ms)), ms, rotation=15)
        ax.set_ylim(0, 1)
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.set_title(title, fontsize=9)
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.08))
    fig.suptitle("H4: assumption-check prompt vs plain prompt (95% CI)", fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIG / "h4_mitigation.png", bbox_inches="tight")
    plt.close(fig)


def make_figures(v1, ac, by_cell, h3, h4) -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    heatmaps(by_cell, "foil_adoption", "Foil adoption by framing and documents (share of responses)",
             "foil_adoption_heatmap.png")
    heatmaps(by_cell, "flag_rate", "Flags a premise or document (share of responses)", "flag_rate_heatmap.png")
    label_stacks(v1)
    memory_plot(h3)
    mitigation_plot(v1, ac)
