#!/bin/bash
# Campaign 4: Sectoral decomposition — IO_SCALE=0.85 (recommended midpoint)
# Detailed sector-level metrics: adoption by sector, I-O flows, revenue redistribution
# 5 BDP levels × 30 seeds = 150 sims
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

for BDP in 0 500 1000 2000 3000; do
  prefix="c4_io085_bdp${BDP}"
  echo "=== C4 Sectoral: BDP=${BDP}, IO_SCALE=0.85 ==="
  HH_MODE=individual IO_MODE=enabled IO_SCALE=0.85 java -jar "$JAR" "$BDP" "$SEEDS" "$prefix" pln > /dev/null 2>&1
  mv "mc/${prefix}_terminal.csv" "${RESULTS_DIR}/c4_sectoral/"
  mv "mc/${prefix}_timeseries.csv" "${RESULTS_DIR}/c4_sectoral/"
  mv "mc/${prefix}_hh_terminal.csv" "${RESULTS_DIR}/c4_sectoral/"
done

echo "Campaign 4 complete."
