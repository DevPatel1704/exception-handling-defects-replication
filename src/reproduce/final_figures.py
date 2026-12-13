"""Figures added for the final report (the other figures come from src/reproduce/context_summary.py).

fig_overview      study overview: reproduction, replication and extension tracks, and the validation checks
fig_robustness    (a) Hibernate 5.1 R2 increase over BASE under every check (kept run, analyzer runs, strict labels,
                  bootstrap interval of check R7); (b) check R6: the random-forest TRAD+AP PR-AUC gain on Hibernate 5.1
                  (strict labels) per seed, with corrected resampled-t 95% intervals

Usage: python src/reproduce/final_figures.py      Writes results/figures/fig_{overview,robustness}.{pdf,png}
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / "results" / "figures"
BLUE, ORANGE, GREEN = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.family": "serif", "font.size": 7, "axes.edgecolor": INK2, "axes.linewidth": 0.8,
                     "xtick.color": INK2, "ytick.color": INK2})


def box(ax, x, y, w, h, title, body, edge, fill="#ffffff", tsize=6.6, bsize=5.7):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.012",
                                linewidth=0.9, edgecolor=edge, facecolor=fill))
    ax.text(x + w / 2, y + h - 0.012, title, ha="center", va="top", fontsize=tsize, fontweight="bold", color=INK)
    ax.text(x + w / 2, y + h - 0.045, body, ha="center", va="top", fontsize=bsize, color=INK2, linespacing=1.25)


def arrow(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", lw=0.8, color=INK2, shrinkA=0, shrinkB=0, mutation_scale=7))


def fig_overview():
    fig = plt.figure(figsize=(3.5, 3.15))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    # source
    box(ax, 0.03, 0.845, 0.94, 0.14, "Original study: de Pádua and Shang, MSR 2018",
        "Released data and R scripts: Hadoop 2.6, Hibernate 5.0, Umbraco 7.6\n"
        "BASE vs. BSFC (+ flow) vs. BSAP (+ anti-patterns); optimism-reduced R²", INK2, "#f4f3f0")
    cols = [(0.03, "Reproduction", BLUE, "RQ1, RQ2",
             "Authors' data and\nscripts, re-run\n\nPatches D1 (bug),\nD2 (R 4.3), D7 (guard)\n\nCompare with the\npaper's Tables 4, 5"),
            (0.355, "Replication", ORANGE, "RQ1, RQ2",
             "4 new Java releases:\nHibernate 5.1,\nZooKeeper 3.6/3.7/3.9\n\nOur pipeline: git,\nJira, lizard, JTratch\n\nSame models; S1"),
            (0.68, "Extension", GREEN, "RQ3, RQ4",
             "All 7 contexts\n\nLR, RF, XGBoost;\nTRAD vs. TRAD+EH;\n5-fold CV × 10, PR-AUC\n\nTreeSHAP vs.\nsignificant predictors")]
    for x, title, c, rq, body in cols:
        box(ax, x, 0.335, 0.29, 0.455, title, body, c)
        ax.text(x + 0.145, 0.35, rq, ha="center", va="bottom", fontsize=6.4, color=c, fontweight="bold")
        arrow(ax, x + 0.145, 0.845, x + 0.145, 0.79)
        arrow(ax, x + 0.145, 0.335, x + 0.145, 0.29)
    arrow(ax, 0.32, 0.47, 0.355, 0.47)   # validated method feeds the replication
    arrow(ax, 0.645, 0.47, 0.68, 0.47)   # new-release data feed the extension
    box(ax, 0.03, 0.085, 0.94, 0.205, "Reliability checks (Section V)",
        "Faithfulness: C1 reproduction, C2 metrics vs. authors', C3 guard D7\n"
        "Measurement and labels: C4 analyzer re-runs, C5 S1, C6 strict labels\n"
        "Statistics: C7 Holm, C9 strict-label RQ3, R6 five seeds, R7 bootstrap\n"
        "Artifacts: C8 unit tests, C10 and R8 clean-clone reruns", INK2, "#f4f3f0", bsize=5.6)
    arrow(ax, 0.5, 0.085, 0.5, 0.05)
    ax.text(0.5, 0.042, "Verdict per original claim (Table VIII) and tagged reproducibility package",
            ha="center", va="top", fontsize=6.3, color=INK, style="italic")
    for ext in ("pdf", "png"):
        fig.savefig(FIG / f"fig_overview.{ext}", dpi=300)
    plt.close(fig)


def corrected_ci(mean, sd, j=50, test_train=0.25):
    se = sd * (1 / j + test_train) ** 0.5
    t = stats.t.ppf(0.975, j - 1)
    return mean - t * se, mean + t * se


def fig_robustness():
    s = pd.read_csv(ROOT / "results" / "contexts_summary.csv")
    h = s[s.context == "Hibernate 5.1"].iloc[0]
    strict = {"BASE": 0.209, "BSFC": 0.263, "BSAP": 0.250}
    b = pd.read_csv(ROOT / "results" / "new" / "hibernate-5.1" / "bootstrap_r2" / "bootstrap_r2_increase.csv")
    b = b.set_index("comparison")
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(3.5, 3.7), gridspec_kw=dict(height_ratios=[1, 1.05], hspace=0.7))

    # (a) R2 increase over BASE
    base = h.BASE_r2
    rows = [("BSFC", ORANGE, "BSFC - BASE", h.BSFC_r2 - base, (0.275 - base, 0.289 - base), strict["BSFC"] - strict["BASE"]),
            ("BSAP", GREEN, "BSAP - BASE", h.BSAP_r2 - base, (h.BSAP_r2 - base, h.BSAP_r2 - base), strict["BSAP"] - strict["BASE"])]
    for i, (m, c, key, kept, (lo, hi), st) in enumerate(rows):
        y0 = 1 - i
        ci = b.loc[key]
        a1.plot([ci.ci_low, ci.ci_high], [y0 - 0.22] * 2, color=c, lw=2, solid_capstyle="round")
        a1.plot(ci.observed, y0 - 0.22, "o", ms=4.5, mfc="white", mec=c, mew=1.2)
        a1.plot([lo, hi], [y0 + 0.02] * 2, color=INK2, lw=3, alpha=0.35, solid_capstyle="round")
        a1.plot(kept, y0 + 0.02, "s", ms=4.5, color=c, mec="white", mew=0.6)
        a1.plot(st, y0 + 0.24, "D", ms=4.2, color=c, mec="white", mew=0.6)
    a1.axvline(0, color=INK, lw=0.8)
    a1.set_yticks([1, 0], ["BSFC − BASE\n(RQ1)", "BSAP − BASE\n(RQ2)"], fontsize=6.5)
    a1.set_ylim(-0.5, 1.5); a1.set_xlim(-0.04, 0.12); a1.set_xticks([-0.025, 0, 0.025, 0.05, 0.075, 0.1])
    a1.set_xlabel("Hibernate 5.1: R² increase over BASE", fontsize=6.5, color=INK2)
    a1.grid(axis="x", color=GRID, lw=0.6); a1.set_axisbelow(True)
    for sp in ("top", "right"):
        a1.spines[sp].set_visible(False)
    from matplotlib.lines import Line2D
    hd = [Line2D([], [], marker="s", ls="", color=INK2, ms=4, label="kept run"),
          Line2D([], [], color=INK2, lw=3, alpha=0.35, label="4 analyzer runs"),
          Line2D([], [], marker="D", ls="", color=INK2, ms=4, label="strict labels"),
          Line2D([], [], marker="o", ls="-", mfc="white", color=INK2, ms=4, label="bootstrap 95% (R7)")]
    a1.legend(handles=hd, fontsize=5.6, frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.42, 1.32),
              handletextpad=0.4, columnspacing=1.2, handlelength=1.6)
    a1.set_title("(a)", loc="left", fontsize=7, color=INK, x=-0.3, y=1.02)

    # (b) R6: RF TRAD+AP PR-AUC gain per seed
    seeds = [2018, 2019, 2020, 2021, 2022, 2023]
    for k, seed in enumerate(seeds):
        sub = "ml" if seed == 2018 else f"ml_seed{seed}"
        u = pd.read_csv(ROOT / "results" / "new" / "hibernate-5.1" / "strict" / sub / "ml_uplift.csv")
        r = u[(u.learner == "RF") & (u.feature_set == "TRAD+AP") & (u.metric == "pr_auc")].iloc[0]
        lo, hi = corrected_ci(r.delta_mean, r.delta_std)
        sig = bool(r.significant_holm)
        a2.plot([lo, hi], [k, k], color=ORANGE, lw=1.6, solid_capstyle="round")
        a2.plot(r.delta_mean, k, "o", ms=5, mfc=ORANGE if sig else "white", mec=ORANGE, mew=1.2)
        a2.text(0.205, k, f"p_Holm {r.p_holm:.3f}", fontsize=5.6, va="center", ha="right", color=INK2)
    a2.axvline(0, color=INK, lw=0.8)
    a2.set_yticks(range(len(seeds)), [f"{s}{' (E1)' if s == 2018 else ''}" for s in seeds], fontsize=6.3)
    a2.invert_yaxis(); a2.set_xlim(-0.02, 0.21)
    a2.set_xlabel("ΔPR-AUC, RF TRAD+AP − TRAD (95% corrected-t interval)", fontsize=6.5, color=INK2)
    a2.set_ylabel("Seed", fontsize=6.5, color=INK2)
    a2.grid(axis="x", color=GRID, lw=0.6); a2.set_axisbelow(True)
    for sp in ("top", "right"):
        a2.spines[sp].set_visible(False)
    hd2 = [Line2D([], [], marker="o", ls="", mfc=ORANGE, mec=ORANGE, ms=4.5, label="Holm-significant"),
           Line2D([], [], marker="o", ls="", mfc="white", mec=ORANGE, ms=4.5, label="not significant")]
    a2.legend(handles=hd2, fontsize=5.8, frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.45, 1.2))
    a2.set_title("(b)", loc="left", fontsize=7, color=INK, x=-0.3, y=1.02)
    fig.subplots_adjust(left=0.25, right=0.97, top=0.9, bottom=0.1)
    for ext in ("pdf", "png"):
        fig.savefig(FIG / f"fig_robustness.{ext}", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    fig_overview()
    fig_robustness()
    print("wrote results/figures/fig_overview.{pdf,png}, fig_robustness.{pdf,png}")
