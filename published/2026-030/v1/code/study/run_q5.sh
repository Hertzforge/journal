#!/bin/zsh
# Runs the study's own scripts in order; the scripts from the independent review are run separately. Two worker processes, one thread each; a job whose result file exists is skipped.
export PY=${PY:-python3} W=${Q5_WORK:-$PWD/work}; export Q5_WORK=$W; mkdir -p $W
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; cd ${0:a:h}
[ -f $W/modelA.npz ] || $PY build_barc.py > $W/build.log 2>&1
[ -f $W/check.log ] || $PY check_models.py A B0 B1 > $W/check.log 2>&1
# result file, then the job
jobs=("e1_A.json e1_size.py A" "e3_A_0.npz e3_envelope.py A 0" "e3_B0_0.npz e3_envelope.py B0 0" "e1_B0.json e1_size.py B0")
for e in 0 1 2 3 4 5 6 7; do for m in A B0; do jobs+=("x2_${m}_$e.npz e2b_extended.py $m $e" "e2_${m}_$e.npz e2_narrow.py $m $e"); done; done
for d in 3 4 5; do jobs+=("x3_A_$d.npz e3b_envelope.py A $d" "x3_B0_$d.npz e3b_envelope.py B0 $d"); done
for d in 1 2; do jobs+=("e3_A_$d.npz e3_envelope.py A $d" "e3_B0_$d.npz e3_envelope.py B0 $d"); done
for e in 0 1 2 3; do jobs+=("x2_B1_$e.npz e2b_extended.py B1 $e" "e2_B1_$e.npz e2_narrow.py B1 $e"); done
printf '%s\n' $jobs | xargs -P 2 -L 1 zsh -c '[ -f $W/$1 ] || $PY ${@:2} > $W/${1%.*}.log 2>&1' run
$PY analyze.py > $W/tables.txt 2>&1 && $PY paired.py > $W/paired.txt 2>&1 && $PY diag_stress.py 0 > $W/diag_stress.txt 2>&1
echo all done
