#!/usr/bin/env bash
# Reproduce all results for the three KEM configurations.
# Requires tamarin-prover >= 1.10 and maude 3.x
#   e.g. Ubuntu/WSL:  nix profile install nixpkgs#tamarin-prover nixpkgs#maude
set -uo pipefail
export LANG=C.UTF-8 LC_ALL=C.UTF-8
mkdir -p results
run() {  # name flags...
  local name=$1; shift
  local t0=$(date +%s)
  tamarin-prover -d=0 "$@" --prove --stop-on-trace=SEQDFS pqxdh_faithful.spthy \
    --output=results/proved_${name}.spthy > results/${name}.log 2>&1
  echo "=== ${name} ($*)  wall-clock: $(( $(date +%s)-t0 ))s"
  grep -E '^  [A-Za-z0-9_]+ \((all-traces|exists-trace)\)' results/${name}.log
}
run binding
run nonbinding -D=NONBINDING
run nonbinding_kdfpk -D=NONBINDING -D=KDFPK
