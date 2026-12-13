# Exception handling practices vs. post-release defects: replication + extensions

Graduate Software Maintenance & Evolution group project. We replicate and extend

> G. B. de Pádua and W. Shang. *Studying the Relationship between Exception Handling Practices and Post-release
> Defects.* MSR 2018. doi:[10.1145/3196398.3196435](https://doi.org/10.1145/3196398.3196435) ·
> replication package: <https://guipadua.github.io/eh-model-defects2018/>

The paper builds explanatory logistic models (BASE = traditional metrics; BSFC = BASE + exception-flow
characteristics; BSAP = BASE + 17 catch anti-patterns) for Hadoop 2.6, Hibernate 5.0 and Umbraco 7.6, and compares
optimism-reduced Nagelkerke R². No causal claims.

| RQ | Question | Where |
|---|---|---|
| RQ1 (replication) | Do exception-flow characteristics add explanatory power? | Phase 0, Phase 2 |
| RQ2 (replication) | Do exception-handling anti-patterns add explanatory power? | Phase 0, Phase 2 |
| RQ3 (extension) | Do EH metrics improve ML *prediction* over traditional metrics? | Phase A |
| RQ4 (extension) | Which EH features drive predictions (SHAP), and do they agree with RQ1–2? | Phase A |

## Final report and results (2026-12-13, tag `final-paper`)

Final paper: [`docs/reports/Final_Group8_Report.pdf`](docs/reports/Final_Group8_Report.pdf) (Word source:
`docs/reports/Final_Group8_Report.docx`). Earlier milestone reports are in `docs/reports/`. All contexts side by side:
[`results/contexts_summary.md`](results/contexts_summary.md); figures in [`results/figures/`](results/figures/);
decision rules and their outcomes in [`docs/DECISION_RULES.md`](docs/DECISION_RULES.md).

* **Reproduction (authors' data):** the released R scripts build "BSFC" from the anti-pattern data (bug D1). With a
  one-line fix, **all 9 Table 4 R² values reproduce within ±0.004 and all 35 Table 5 entries to rounding.**
  → [`results/reproduction_comparison.md`](results/reproduction_comparison.md)
* **Replication (4 new releases, partial: approximate product and flow metrics):** Hibernate 5.1.0 keeps the paper's
  ordering (BASE 0.238 < BSAP 0.264 < BSFC 0.275) on all labels, strict labels and every analyzer run, but the
  bootstrap 95% intervals of both increases include 0 (check R7), so the evidence is **Weak**. On ZooKeeper
  3.6.0 / 3.7.0 / 3.9.0 the EH models add nothing once the paper's retention rule is applied (S1: −0.006 to +0.035).
  Significant EH predictors change from release to release.
* **RQ3 (prediction):** no Holm-significant gain in 189 tests on all labels; on strict labels one random-forest gain
  (Hibernate 5.1) was significant in only 3 of 5 new seeds (rule R6 needs 4), so RQ3 is a **null result**.
  → [`results/multiseed_rq3.md`](results/multiseed_rq3.md)
* **RQ4 (SHAP):** a traditional metric is the top feature in 6 of 7 contexts; 0–6 of the top-10 EH features match a
  significant explanatory predictor.
* **Reliability checks:** analyzer re-runs (only 6 flow metrics vary), strict relabelling of all 321 issue–commit
  links, Holm correction, five extra seeds, bootstrap intervals, unit tests and a fresh-clone rerun in a newly created
  environment (check R8) → [`results/rerun_check/rerun_comparison.md`](results/rerun_check/rerun_comparison.md)

### Where each table and figure of the final report comes from

Run everything through `./envrun.sh` (see below). Paths are relative to the repository root.

| Report item | Command | Output |
|---|---|---|
| Table IV (reproduction), check C1 | `bash src/reproduce/fetch_package.sh`; `Rscript src/reproduce/run_original.R fixed`; `python src/reproduce/build_comparison.py` | `results/reproduce/fixed/`, `results/reproduction_comparison.md` |
| Table III (contexts), new-release data | `python src/pipeline/run_target.py <id> --repeats 10` | `data/new/<id>/`, `results/new/<id>/` |
| Fig. 2, Tables V–VI, Fig. 4, Fig. 6 | `Rscript src/reproduce/run_original.R fixed [--force-sig] --input data/new/<id>/input --out results/new/<id>`; `python src/ml/train_eval.py ...`; `python src/explain/shap_analysis.py ...`; `python src/reproduce/context_summary.py` | `results/contexts_summary.*`, `results/figures/fig_{r2_contexts_col,ml_uplift,shap_groups}.*` |
| Fig. 3 (check C4) | `python -W ignore src/collect/analyzer_variance.py <id> --runs 10` | `results/new/<id>/variance/`, `results/figures/fig_bsfc_variance.*` |
| Check C6 / C9 (strict labels) | `python -W ignore src/collect/strict_labels.py <id>`; `train_eval.py` on `results/new/<id>/strict/fixed/` | `results/new/<id>/strict/` |
| Check R6, Fig. 5b | `train_eval.py --seed S --out results/new/<id>/strict/ml_seedS` (S = 2019…2023); `python src/ml/multiseed_summary.py` | `results/multiseed_rq3.*` |
| Check R7, Fig. 5a | `Rscript src/reproduce/run_original.R fixed --dump-models --input data/new/hibernate-5.1/input --out <dir>`; `Rscript src/explain/bootstrap_r2_increase.R <dir>/fixed results/new/hibernate-5.1/bootstrap_r2 1000` | `results/new/hibernate-5.1/bootstrap_r2/` |
| Fig. 1, Fig. 5 | `python src/reproduce/final_figures.py` | `results/figures/fig_{overview,robustness}.*` |
| Check C8 / R8 | `python -m unittest discover -s tests`; `bash src/reproduce/rerun_check.sh <repo> <tag> <work dir>` | `results/rerun_check/` |

## Reproduce everything from scratch

Prerequisites: git, conda (Anaconda/Miniconda), bash (Git Bash on Windows), ~10 GB disk, ≥ 8 GB RAM recommended.

```bash
git clone <this repo> && cd exception-handling-replication
conda env create -n ehrepl -f environment.yml
# Windows only: conda-forge's ModelMetrics DLL is broken, so replace it (caret needs it); see docs/ENVIRONMENT.md
./envrun.sh Rscript -e 'install.packages("ModelMetrics", repos="https://cloud.r-project.org", type="win.binary", lib=.libPaths()[1])'

# Phase 0: reproduce the paper (~37 min per run)
bash src/reproduce/fetch_package.sh
./envrun.sh Rscript src/reproduce/run_original.R asis
./envrun.sh Rscript src/reproduce/run_original.R fixed
./envrun.sh python src/reproduce/build_comparison.py

# Phase A: ML + SHAP on the released data (~30 min)
./envrun.sh jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3600 notebooks/phaseA_ml_shap.ipynb

# Phase 1: new-release data (Hibernate 5.1.0; ~1 h incl. ~35 min JTratch)
for s in clone_repo process_metrics defect_mining traditional_metrics run_analyzers build_dataset; do
  ./envrun.sh python -W ignore src/collect/$s.py hibernate-5.1; done
# pipeline validation against the authors' values (Hibernate 5.0.0.Final)
for s in clone_repo run_analyzers; do ./envrun.sh python src/collect/$s.py hibernate-5.0-validation; done
./envrun.sh python -W ignore src/collect/validate_against_original.py

# Phase 2: the authors' models on the new data
./envrun.sh Rscript src/reproduce/run_original.R fixed --input data/new/hibernate-5.1/input --out results/new/hibernate-5.1
./envrun.sh python src/reproduce/build_comparison.py

# Milestone 3: more contexts, Holm, analyzer variance, sensitivity S1, validation packets, summary + figures
# (full list with timings: docs/REPRODUCTION.md §9)
./envrun.sh python src/pipeline/run_target.py zookeeper-release-3.7.0 --repeats 10
./envrun.sh python src/ml/train_eval.py --from-folds
./envrun.sh python -W ignore src/collect/analyzer_variance.py zookeeper-release-3.6.0 --runs 10
./envrun.sh Rscript src/reproduce/run_original.R fixed --force-sig --input data/new/zookeeper-release-3.6.0/input --out results/new/zookeeper-release-3.6.0
./envrun.sh python -W ignore src/collect/strict_labels.py zookeeper-release-3.6.0
./envrun.sh python src/reproduce/context_summary.py

# Final report: checks R6-R8 and the two added figures (docs/DECISION_RULES.md)
for S in 2019 2020 2021 2022 2023; do for t in hibernate-5.1 zookeeper-release-3.6.0 zookeeper-release-3.7.0 zookeeper-release-3.9.0; do
  ./envrun.sh python src/ml/train_eval.py --data results/new/$t/strict/fixed/all_no_missing_regenerated.csv \
    --groups results/new/$t/strict/fixed/metric_groups.csv --projects $t --repeats 10 --seed $S --out results/new/$t/strict/ml_seed$S; done; done
./envrun.sh python src/ml/multiseed_summary.py                                       # R6 (~100 min in total)
./envrun.sh Rscript src/reproduce/run_original.R fixed --dump-models --input data/new/hibernate-5.1/input --out build/r7_hibernate
./envrun.sh Rscript src/explain/bootstrap_r2_increase.R build/r7_hibernate/fixed results/new/hibernate-5.1/bootstrap_r2 1000   # R7
./envrun.sh python src/reproduce/final_figures.py                                    # Fig. 1 and Fig. 5 of the final report
bash src/reproduce/rerun_check.sh <repo URL or path> final-paper <empty work dir>     # R8: fresh clone + new env, ~32 min

# Dashboard: paste a repository link, get the full pipeline's results (see dashboard/README.md)
./envrun.sh python dashboard/app.py     # http://localhost:8000/
./envrun.sh python -m unittest discover -s tests -v     # offline tests of the dashboard's tag/URL handling
```

`envrun.sh` runs a command inside the `ehrepl` env without `conda activate` (it avoids a `conda run` race on
Windows). Every result file names the command that regenerates it.

## Repository map

```
README.md  CONTRIBUTIONS.md  environment.yml  requirements.txt  r-packages.txt  envrun.sh
docs/
  REPRODUCTION.md      what we ran, outputs, deviations (D1 bug fix, D2 R-4.3 patch, ...), TODOs
  DATA.md              data sources, tags + commit SHAs, collection/cleaning, validation, limitations, "no LLM"
  ENVIRONMENT.md       OS, R/Python/Java versions, unavailable tools
  aggregation_rules/   the authors' metric & aggregation-rule sheets (exported)
external/              authors' package + JTratch/NTratch clones (gitignored; fetch_package.sh)
data/
  original/all_no_missing.csv   authors' released merged dataset (provenance in docs/DATA.md)
  new/<target>/        provenance.json, process/product/defect metrics, input/File_Level-*.csv,
                       manual_validation_sample.csv (raw analyzer output and repos are gitignored)
src/
  reproduce/   fetch_package.sh, run_original.R (authors' notebooks, asis|fixed, --input/--out, --force-sig), build_comparison.py,
               context_summary.py (all contexts: tables + figures)
  collect/     targets.json, clone_repo, process_metrics, defect_mining, traditional_metrics, run_analyzers,
               aggregate_jtratch (rule re-implementation), build_dataset, validate_against_original, history (git/Jira),
               analyzer_variance (T10), strict_labels (label-noise check V2)
  model/       (Phase 2 uses src/reproduce/run_original.R --input; see src/model/README.md)
  ml/          common.py (data + feature groups), train_eval.py (RQ3)
  explain/     shap_analysis.py (RQ4)
notebooks/     phaseA_ml_shap.ipynb (reruns RQ3 + RQ4 end to end)
results/       reproduction_comparison.{csv,md}, reproduction_table5.csv, reproduce/{asis,fixed}/,
               ml_*.{csv,md}, shap_*.{png,csv,md}, pipeline_validation_hibernate-5.0.*, new/<target>/, new_context_comparison.csv
src/pipeline/  run_target.py (whole pipeline for one target), targets_api.py (URL/tag validation, suggestions),
               summary.py (results/new/<target>/summary.json)
dashboard/     app.py (local server + job worker), index.html + assets/ (ExceptionLab UI: ES modules, no build)
tests/         offline unit tests; tests/ui/ headless-browser UI tests (puppeteer-core)
```

## Use of LLMs

The analysis pipeline uses **no LLM**. The initial scaffold of this repository was written with an LLM coding
assistant; the disclosure is in [CONTRIBUTIONS.md](CONTRIBUTIONS.md).
