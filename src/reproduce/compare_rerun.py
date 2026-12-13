"""Check R8: compare a fresh-clone rerun (src/reproduce/rerun_check.sh) with the committed results.

For every model set rerun (Phase 0 reproduction; 4 new releases as released, with S1 and on strict labels) it compares
each model of base_test_2.csv: optimism-reduced R2 (r2_c_r), apparent R2 (r2_r), final formula and significant
predictors. It also compares the R7 bootstrap interval and the ZooKeeper 3.7.0 RQ3 results (mean PR-AUC, ROC-AUC, F1).
Rule R8: any R2 that differs by more than 0.005 is flagged as not reproducible.

Usage (from the clone's root): python src/reproduce/compare_rerun.py rerun_check
Writes: rerun_check/rerun_comparison.csv and rerun_check/rerun_comparison.md
"""
import sys
from pathlib import Path

import pandas as pd

TOL = 0.005
TARGETS = ["hibernate-5.1", "zookeeper-release-3.6.0", "zookeeper-release-3.7.0", "zookeeper-release-3.9.0"]


def model_pairs(out: Path):
    yield "Reproduction (authors' data)", out / "reproduce" / "fixed", Path("results/reproduce/fixed")
    for t in TARGETS:
        yield f"{t} as released", out / t / "fixed", Path(f"results/new/{t}/fixed")
        yield f"{t} S1", out / t / "fixed_forcesig", Path(f"results/new/{t}/fixed_forcesig")
        yield f"{t} strict labels", out / t / "strict" / "fixed", Path(f"results/new/{t}/strict/fixed")


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "rerun_check")
    rows = []
    for label, new_dir, old_dir in model_pairs(out):
        n, o = new_dir / "base_test_2.csv", old_dir / "base_test_2.csv"
        if not n.exists() or not o.exists():
            rows.append(dict(set=label, model="(missing)", status="MISSING"))
            continue
        dn, do = pd.read_csv(n).set_index(["project", "name"]), pd.read_csv(o).set_index(["project", "name"])
        for name in do.index:
            if name not in dn.index:
                rows.append(dict(set=label, model=" ".join(name), status="MISSING"))
                continue
            a, b = do.loc[name], dn.loc[name]
            d_c, d_a = abs(num(a.r2_c_r) - num(b.r2_c_r)), abs(num(a.r2_r) - num(b.r2_r))
            same_form = str(a.final_form) == str(b.final_form)
            same_sig = str(a.signifcant_r) == str(b.signifcant_r)
            both_nan = pd.isna(num(a.r2_c_r)) and pd.isna(num(b.r2_c_r))
            ok = both_nan or (d_c <= TOL and (pd.isna(d_a) or d_a <= TOL))
            rows.append(dict(set=label, model=" ".join(name), r2_c_committed=num(a.r2_c_r), r2_c_rerun=num(b.r2_c_r),
                             abs_diff_r2_c=0.0 if both_nan else d_c, abs_diff_r2_apparent=0.0 if both_nan else d_a,
                             same_formula=same_form, same_significant=same_sig,
                             status="OK" if ok and same_form and same_sig else ("OK (R2)" if ok else "FLAG")))
    res = pd.DataFrame(rows)

    extra = []
    b_new = out / "hibernate-5.1" / "bootstrap_r2" / "bootstrap_r2_increase.csv"
    b_old = Path("results/new/hibernate-5.1/bootstrap_r2/bootstrap_r2_increase.csv")
    if b_new.exists():
        bn, bo = pd.read_csv(b_new).set_index("comparison"), pd.read_csv(b_old).set_index("comparison")
        for c in bo.index:
            d = max(abs(bo.loc[c, k] - bn.loc[c, k]) for k in ("observed", "ci_low", "ci_high"))
            extra.append(dict(check="R7 bootstrap " + c, max_abs_diff=d, status="OK" if d <= TOL else "FLAG"))
    m_new = out / "zookeeper-release-3.7.0" / "ml" / "ml_results.csv"
    m_old = Path("results/new/zookeeper-release-3.7.0/ml/ml_results.csv")
    if m_new.exists():
        key = ["learner", "feature_set"]
        mn, mo = pd.read_csv(m_new).set_index(key), pd.read_csv(m_old).set_index(key)
        cols = [c for c in ("pr_auc_mean", "roc_auc_mean", "f1_mean") if c in mo.columns]
        d = max((mo[c] - mn.loc[mo.index, c]).abs().max() for c in cols)
        extra.append(dict(check="RQ3 ZooKeeper 3.7.0 (12 learner x feature-set means)", max_abs_diff=d,
                          status="OK" if d <= TOL else "FLAG"))
    ext = pd.DataFrame(extra)

    res.to_csv(out / "rerun_comparison.csv", index=False)
    flagged = int((res.status == "FLAG").sum() + (ext.status == "FLAG").sum() if len(ext) else (res.status == "FLAG").sum())
    lines = ["# Check R8: fresh-clone rerun vs. committed results", "",
             f"Models compared: {len(res)}; max |Δ optimism-reduced R²| = {res.abs_diff_r2_c.max():.4f}; "
             f"max |Δ apparent R²| = {res.abs_diff_r2_apparent.max():.4f}; identical final formulas: "
             f"{int(res.same_formula.sum())}/{len(res)}; identical significant predictors: {int(res.same_significant.sum())}/{len(res)}.",
             f"Rule R8 (tolerance ±{TOL} R²): **{flagged} result(s) flagged**.", "",
             "| Model set | Models | max Δ R² (opt.-reduced) | max Δ R² (apparent) | Same formulas | Status |",
             "|---|---:|---:|---:|---:|---|"]
    for s, g in res.groupby("set", sort=False):
        st = "FLAG" if (g.status == "FLAG").any() else ("MISSING" if (g.status == "MISSING").any() else "OK")
        lines.append(f"| {s} | {len(g)} | {g.abs_diff_r2_c.max():.4f} | {g.abs_diff_r2_apparent.max():.4f} | "
                     f"{int(g.same_formula.sum())}/{len(g)} | {st} |")
    if len(ext):
        lines += ["", "| Other check | max abs. difference | Status |", "|---|---:|---|"]
        lines += [f"| {r.check} | {r.max_abs_diff:.4f} | {r.status} |" for r in ext.itertuples()]
    (out / "rerun_comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.stdout.buffer.write(("\n".join(lines) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
