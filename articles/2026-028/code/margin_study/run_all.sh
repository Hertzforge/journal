#!/bin/sh
# Every number of the margin study from a clean start. Copyright 2026 Kevin Cross. MIT license.
# sh run_all.sh WORK RESULTS PYTHON BENCHMARK_REPOSITORY [PARALLEL]     About 1.2 CPU-hours.
set -e
cd "$(dirname "$0")"; W=$1; RES=$2; PY=$3; CODE=$4; N=${5:-2}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p "$W" "$RES"
$PY derivations.py > "$RES/derivation_checks.json"
[ -f "$W/barc_lab.npz" ] || $PY solve_box.py "$W"
{ seq 0 19 | sed 's/^/barc /'; seq 0 9 | sed 's/^/frame /'; } |
  xargs -P "$N" -L 1 sh -c '[ -f "$0/$3_$(printf %02d $4).json" ] || "$1" run_trials.py $3 "$0" $4 "$2"' "$W" "$PY" "$CODE"
$PY where_to_state.py barc "$W"
$PY where_to_state.py frame "$W" "$CODE"
$PY gather.py "$W" "$RES"
$PY hypotheses.py "$W" > "$RES/hypotheses.json"
