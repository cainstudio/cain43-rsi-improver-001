#!/bin/sh
# ARX confirmatory pipeline. Usage: sh run_confirm.sh ROUND N [WORKERS]
# 1 seeds from the preregistered drand round  2 run worlds  3 analysis  4 raw lock (audit round = future round)
set -e
cd "$(dirname "$0")"
R=$1; N=$2; P=${3:-2}
mkdir -p confirm
python3 -I -B code/derive_seeds_arx.py "$R" "$N" > confirm/SEEDS.json
python3 -I -c "import json;print('\n'.join(map(str,json.load(open('confirm/SEEDS.json'))['seeds'])))" |
  xargs -P "$P" -I{} sh -c 'nice -n 10 python3 -I -B code/arx.py {} --lib1 ../../code code/CONFIG.json > confirm/world_{}.json'
python3 -I -B code/analyze_arx.py confirm/ANALYSIS.json confirm/world_*.json > confirm/ANALYSIS_STDOUT.txt
python3 -I -B code/raw_lock.py confirm
