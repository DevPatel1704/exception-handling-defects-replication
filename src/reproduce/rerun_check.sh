#!/usr/bin/env bash
# Check R8 (docs/DECISION_RULES.md): rerun the package from a fresh clone and compare with the committed results.
#
# 1. Clones <source> at <ref> into <work>/repo (an empty folder; nothing is shared with the working copy).
# 2. Creates a NEW conda environment from the clone's environment.yml in <work>/env (unless EHREPL_PREFIX is set),
#    and applies the documented Windows ModelMetrics fix (docs/ENVIRONMENT.md).
# 3. Downloads the authors' package (fetch_package.sh verifies 7 SHA-256 sums) and runs the unit tests.
# 4. Regenerates, from the committed inputs only: the Phase 0 reproduction (Table 4/5), the BASE/BSFC/BSAP models of
#    the 4 new releases (as released, S1, strict labels), the R7 bootstrap interval, and RQ3 on ZooKeeper 3.7.0
#    (seed 2018, 5x10 CV).
# 5. Writes <work>/repo/rerun_check/ and compares it with the committed results (src/reproduce/compare_rerun.py):
#    any optimism-reduced R2 that differs by more than 0.005 is flagged as not reproducible (rule R8).
#
# Usage: bash src/reproduce/rerun_check.sh <source repo path or URL> <ref> <work dir>
# Time: ~32 min on a 12-core laptop with a warm conda package cache (environment 5 min, reproduction 6-37 min, rest 20 min).
set -euo pipefail
SRC="${1:?source repository}"; REF="${2:-HEAD}"; WORK="${3:?work dir}"
mkdir -p "$WORK"; WORK="$(cd "$WORK" && pwd)"
LOG="$WORK/rerun_check.log"; : > "$LOG"
step() { echo "=== $(date '+%F %T') $*" | tee -a "$LOG"; }

step "clone $SRC @ $REF"
rm -rf "$WORK/repo"; git clone -q "$SRC" "$WORK/repo"
cd "$WORK/repo"; git checkout -q "$REF"; echo "commit $(git rev-parse HEAD)" | tee -a "$LOG"

if [ -z "${EHREPL_PREFIX:-}" ]; then
  step "create a fresh conda environment from environment.yml"
  conda env create -q -p "$WORK/env" -f environment.yml >> "$LOG" 2>&1
  export EHREPL_PREFIX="$(cygpath -w "$WORK/env" 2>/dev/null || echo "$WORK/env")"
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*)
    step "Windows: ModelMetrics CRAN binary (docs/ENVIRONMENT.md)"
    ./envrun.sh Rscript -e 'install.packages("ModelMetrics", repos="https://cloud.r-project.org", type="win.binary", lib=.libPaths()[1])' >> "$LOG" 2>&1 ;;
  esac
fi
echo "environment $EHREPL_PREFIX" | tee -a "$LOG"
./envrun.sh python --version | tee -a "$LOG"; ./envrun.sh Rscript -e 'cat(R.version.string, "rms", as.character(packageVersion("rms")), "\n")' | tee -a "$LOG"

step "fetch the authors' package (SHA-256 check)"
bash src/reproduce/fetch_package.sh >> "$LOG" 2>&1 && echo "fetch_package.sh: all checksums OK" | tee -a "$LOG"

step "unit tests"
./envrun.sh python -m unittest discover -s tests 2>&1 | tail -3 | tee -a "$LOG"

OUT=rerun_check
step "Phase 0 reproduction (fixed)"
./envrun.sh Rscript src/reproduce/run_original.R fixed --input external/scripts_with_input_data/input --out $OUT/reproduce >> "$LOG" 2>&1
for t in hibernate-5.1 zookeeper-release-3.6.0 zookeeper-release-3.7.0 zookeeper-release-3.9.0; do
  step "models $t (as released, S1, strict)"
  ./envrun.sh Rscript src/reproduce/run_original.R fixed --input data/new/$t/input --out $OUT/$t >> "$LOG" 2>&1
  ./envrun.sh Rscript src/reproduce/run_original.R fixed --force-sig --input data/new/$t/input --out $OUT/$t >> "$LOG" 2>&1
  ./envrun.sh Rscript src/reproduce/run_original.R fixed --input data/new/$t/input_strict --out $OUT/$t/strict >> "$LOG" 2>&1
done

step "R7 bootstrap (Hibernate 5.1)"
./envrun.sh Rscript src/reproduce/run_original.R fixed --dump-models --input data/new/hibernate-5.1/input --out $OUT/r7 >> "$LOG" 2>&1
./envrun.sh Rscript src/explain/bootstrap_r2_increase.R $OUT/r7/fixed $OUT/hibernate-5.1/bootstrap_r2 1000 >> "$LOG" 2>&1

step "RQ3 on ZooKeeper 3.7.0 (seed 2018, 5x10 CV)"
t=zookeeper-release-3.7.0
./envrun.sh python src/ml/train_eval.py --data $OUT/$t/fixed/all_no_missing_regenerated.csv \
  --groups $OUT/$t/fixed/metric_groups.csv --projects $t --out $OUT/$t/ml --repeats 10 >> "$LOG" 2>&1

step "compare with the committed results"
./envrun.sh python src/reproduce/compare_rerun.py $OUT | tee -a "$LOG"
step "done"
