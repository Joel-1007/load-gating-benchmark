#!/bin/bash
# Parts C and F on lidcns: at most 24 jobs of 2 cores, lowest priority.
cd "$(dirname "$0")/.." || exit 1
mkdir -p exploratory/results/logs
{ for c in null noise_only effect_025 effect_05 effect_05_noise; do for r in 0 1 2 3 4 5 6 7 8 9; do echo "positive_control.py $c $r"; done; done
  for d in FR IT GEFCOM; do for k in 0 1 2 3 4 5 6 7; do echo "gates.py $d $k/8"; done; done; } |
xargs -P 24 -I{} sh -c 'n=$(echo "{}" | tr " /" "__"); docker run --rm --cpus 2 --memory 8g -e OMP_NUM_THREADS=2 -v "$PWD":/work lgb-model:1 nice -n 19 python exploratory/{} > "exploratory/results/logs/$n.log" 2>&1 || echo "FAILED {}"'
echo finished; date
