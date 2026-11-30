#!/usr/bin/env bash
# usage: CFG="-D=NONBINDING" ./run.sh <lemma> [timeout_s] [extra flags...]
export LANG=C.UTF-8 LC_ALL=C.UTF-8
L=$1; T=${2:-600}; shift; shift
mkdir -p results/single
start=$(date +%s)
timeout "$T" tamarin-prover -d=0 $CFG --prove="$L" "$@" pqxdh_faithful.spthy > "results/single/$L.log" 2>&1
rc=$?
res=$(grep -E "^  $L " "results/single/$L.log" | sed 's/^ *//')
[ $rc -eq 124 ] && res="$L: TIMEOUT after ${T}s"
echo "[$CFG] $res  [$(( $(date +%s)-start ))s]"
