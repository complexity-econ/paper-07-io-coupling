#!/bin/bash
# Campaign 1: Baseline validation — no I-O vs I-O (scale=1.0)
# Confirms I-O mechanism activates and SFC identities hold.
# 5 BDP levels × 2 modes × 30 seeds = 300 sims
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
  prefix="c1_noio_bdp${BDP}"
  echo "=== C1 Validation: BDP=${BDP}, no I-O ==="
  HH_MODE=individual java -jar "$JAR" "$BDP" "$SEEDS" "$prefix" pln > /dev/null 2>&1
  mv "mc/${prefix}_terminal.csv" "${RESULTS_DIR}/c1_validation/noio/"
  mv "mc/${prefix}_timeseries.csv" "${RESULTS_DIR}/c1_validation/noio/"
  mv "mc/${prefix}_hh_terminal.csv" "${RESULTS_DIR}/c1_validation/noio/"

  prefix="c1_io_bdp${BDP}"
  echo "=== C1 Validation: BDP=${BDP}, IO_MODE=enabled IO_SCALE=1.0 ==="
  HH_MODE=individual IO_MODE=enabled IO_SCALE=1.0 java -jar "$JAR" "$BDP" "$SEEDS" "$prefix" pln > /dev/null 2>&1
  mv "mc/${prefix}_terminal.csv" "${RESULTS_DIR}/c1_validation/io/"
  mv "mc/${prefix}_timeseries.csv" "${RESULTS_DIR}/c1_validation/io/"
  mv "mc/${prefix}_hh_terminal.csv" "${RESULTS_DIR}/c1_validation/io/"
done

echo "Campaign 1 complete."
