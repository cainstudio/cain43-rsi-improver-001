#!/usr/bin/env bash
# On the run host: the full-scale DEVELOPMENT pilot, LINEAGES x {E, RANDOM} in parallel (one process each).
# Usage: run_pilot_full.sh ENGINE_DIR OUT_DIR "1,2,3,4,5,6,7,8" [CONFIG_JSON]
set -euo pipefail
ROOT=${ROOT:-/srv/rsix}; ED=$1; OUT=$2; SEEDS=$3; CFGJ=${4:-}
mkdir -p "$OUT"; P=$(nproc)
echo "start $(date -u +%FT%TZ) seeds=$SEEDS procs<=$P" | tee -a "$OUT/RUN.log"
for L in ${SEEDS//,/ }; do for A in E RANDOM; do echo "$L $A"; done; done | \
  xargs -P "$P" -L 1 bash -c 'PYTHONPATH='"$ED"'/engine nice -n 10 python3 -I -B '"$ROOT"'/r001/engine/pilot_full.py '"$ED"'/engine '"$ED"'/iti1code '"$OUT"' $0 $1 '"$CFGJ"' > '"$OUT"'/L$0_$1.out 2>&1; echo "L$0 $1 rc=$? $(date -u +%FT%TZ)" >> '"$OUT"'/RUN.log'
echo "end $(date -u +%FT%TZ)" | tee -a "$OUT/RUN.log"
