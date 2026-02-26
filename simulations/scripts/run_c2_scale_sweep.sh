#!/bin/bash
# Campaign 2: IO_SCALE sweep — find critical coupling strength κ_c
# 11 scales × 2 BDP levels × 30 seeds = 660 sims
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CORE_DIR="$(cd "${SCRIPT_DIR}/../../../core" && pwd)"
RESULTS_DIR="$(cd "${SCRIPT_DIR}/../results" && pwd)"
JAR="${CORE_DIR}/target/scala-3.5.2/sfc-abm.jar"
SEEDS=30

if [[ ! -f "${JAR}" ]]; then
  echo "ERROR: JAR not found at ${JAR}. Run: cd ${CORE_DIR} && sbt assembly"
  exit 1
fi

cd "${CORE_DIR}"

for SCALE in 0.0 0.10 0.20 0.30 0.40 0.50 0.60 0.70 0.80 0.90 1.00; do
  SCALE_SAFE=$(echo "$SCALE" | tr '.' '_')
  for BDP in 500 2000; do
    prefix="c2_s${SCALE_SAFE}_bdp${BDP}"
    echo "=== C2 Scale: IO_SCALE=${SCALE}, BDP=${BDP} ==="
    HH_MODE=individual IO_MODE=enabled IO_SCALE="$SCALE" java -jar "$JAR" "$BDP" "$SEEDS" "$prefix" pln > /dev/null 2>&1
    mv "mc/${prefix}_terminal.csv" "${RESULTS_DIR}/c2_scale_sweep/"
    mv "mc/${prefix}_timeseries.csv" "${RESULTS_DIR}/c2_scale_sweep/"
    mv "mc/${prefix}_hh_terminal.csv" "${RESULTS_DIR}/c2_scale_sweep/"
  done
done

echo "Campaign 2 complete."
