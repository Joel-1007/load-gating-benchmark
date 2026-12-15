#!/bin/bash
# Run FR, IT and GEFCOM side by side on lidcns: 3 x 8 workers x 2 cores = 48 cores, lowest priority.
#   ./launch.sh             real run (refused without authorisation)
#   ./launch.sh --rehearsal made-up data
# Safe to start again after an interruption: finished months are kept.
cd "$(dirname "$0")" || exit 1
MODE=$1; LOG=$([ "$MODE" = --rehearsal ] && echo results_rehearsal/logs || echo results/logs); mkdir -p "$LOG"
exec 9>"$LOG/lock"; flock -n 9 || { echo "already running"; exit 1; }
job() { # name, log, arguments
  docker run --rm --name "lgb-$1" --cpus 2 --memory 8g -e OMP_NUM_THREADS=2 -v "$PWD":/work lgb-model:1 \
    nice -n 19 python run_experiment.py "${@:3}" $MODE >> "$LOG/$2.log" 2>&1; }
one() {
  job "$1" "$1" "$1" --epochs-only || { echo "$1 FAILED at the epoch choice"; return 1; }
  local pids=() ok=0
  for k in 0 1 2 3 4 5 6 7; do job "$1-w$k" "$1-w$k" "$1" --worker "$k/8" & pids+=($!); done
  for p in "${pids[@]}"; do wait "$p" || ok=1; done
  [ $ok = 0 ] || { echo "$1 FAILED in a worker"; return 1; }
  job "$1" "$1" "$1" && echo "$1 finished" || { echo "$1 FAILED at the tables"; return 1; }
}
date; for d in FR IT GEFCOM; do one $d & done; wait; date
