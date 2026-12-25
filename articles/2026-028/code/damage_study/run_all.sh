#!/bin/sh
# Every number of the damage study from a clean start. Copyright 2026 Kevin Cross. MIT license.
# sh run_all.sh WORK RESULTS PYTHON BENCHMARK_REPOSITORY [PARALLEL]     Finished missions are skipped.
set -e
cd "$(dirname "$0")"; export DAMAGE_WORK=$1 DAMAGE_RESULTS=$2 BENCHMARK_REPO=$4; PY=$3; N=${5:-2}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p "$DAMAGE_WORK" "$DAMAGE_RESULTS"
[ -f "$DAMAGE_WORK/model_barc.npz" ] || $PY build_box.py
[ -f "$DAMAGE_WORK/model_frame4.npz" ] || $PY build_frames.py
$PY check_forms.py > "$DAMAGE_RESULTS/checks.txt"
$PY derive_examples.py
{
for fam in mixed coherent; do
  for a in 0 10 20 30; do echo "barc $fam 3 $a $((a+10))"; done
  for s in 0 1 2 3 4; do echo "frame$s $fam 3 0 10"; done
  echo "barc $fam 6 0 10"; echo "barc $fam 6 10 20"; echo "frame0 $fam 6 0 10"
  for b in 4 6.4 9; do echo "barc $fam 3 0 10 $b"; echo "frame1 $fam 3 0 5 $b"; done
done
} | xargs -P "$N" -L 1 $PY run_missions.py
$PY run_rainflow.py
$PY gather.py
