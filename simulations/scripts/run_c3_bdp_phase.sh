#!/bin/bash
# Campaign 3: BDP phase diagram — 4 I-O variants across full BDP range
# 21 BDP levels × 4 variants × 30 seeds = 2,520 sims (but ~1,260 unique: noio shared with C1)
# Variants: noio, io_050 (mild), io_075 (moderate), io_090 (strong)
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

BDP_LEVELS="0 250 500 750 1000 1250 1500 1750 2000 2250 2500 2750 3000 3250 3500 3750 4000 4250 4500 4750 5000"

# Variant: no I-O (baseline)
for BDP in $BDP_LEVELS; do
  prefix="c3_noio_bdp${BDP}"
  echo "=== C3 Phase: BDP=${BDP}, no I-O ==="
  HH_MODE=individual java -jar "$JAR" "$BDP" "$SEEDS" "$prefix" pln > /dev/null 2>&1
  mv "mc/${prefix}_terminal.csv" "${RESULTS_DIR}/c3_bdp_phase/noio/"
  mv "mc/${prefix}_timeseries.csv" "${RESULTS_DIR}/c3_bdp_phase/noio/"
  mv "mc/${prefix}_hh_terminal.csv" "${RESULTS_DIR}/c3_bdp_phase/noio/"
done

# Variant: IO_SCALE=0.50
for BDP in $BDP_LEVELS; do
  prefix="c3_io050_bdp${BDP}"
  echo "=== C3 Phase: BDP=${BDP}, IO_SCALE=0.50 ==="
  HH_MODE=individual IO_MODE=enabled IO_SCALE=0.50 java -jar "$JAR" "$BDP" "$SEEDS" "$prefix" pln > /dev/null 2>&1
  mv "mc/${prefix}_terminal.csv" "${RESULTS_DIR}/c3_bdp_phase/io_050/"
  mv "mc/${prefix}_timeseries.csv" "${RESULTS_DIR}/c3_bdp_phase/io_050/"
  mv "mc/${prefix}_hh_terminal.csv" "${RESULTS_DIR}/c3_bdp_phase/io_050/"
done

# Variant: IO_SCALE=0.75
for BDP in $BDP_LEVELS; do
  prefix="c3_io075_bdp${BDP}"
  echo "=== C3 Phase: BDP=${BDP}, IO_SCALE=0.75 ==="
  HH_MODE=individual IO_MODE=enabled IO_SCALE=0.75 java -jar "$JAR" "$BDP" "$SEEDS" "$prefix" pln > /dev/null 2>&1
  mv "mc/${prefix}_terminal.csv" "${RESULTS_DIR}/c3_bdp_phase/io_075/"
  mv "mc/${prefix}_timeseries.csv" "${RESULTS_DIR}/c3_bdp_phase/io_075/"
  mv "mc/${prefix}_hh_terminal.csv" "${RESULTS_DIR}/c3_bdp_phase/io_075/"
done

# Variant: IO_SCALE=0.90
for BDP in $BDP_LEVELS; do
  prefix="c3_io090_bdp${BDP}"
  echo "=== C3 Phase: BDP=${BDP}, IO_SCALE=0.90 ==="
  HH_MODE=individual IO_MODE=enabled IO_SCALE=0.90 java -jar "$JAR" "$BDP" "$SEEDS" "$prefix" pln > /dev/null 2>&1
  mv "mc/${prefix}_terminal.csv" "${RESULTS_DIR}/c3_bdp_phase/io_090/"
  mv "mc/${prefix}_timeseries.csv" "${RESULTS_DIR}/c3_bdp_phase/io_090/"
  mv "mc/${prefix}_hh_terminal.csv" "${RESULTS_DIR}/c3_bdp_phase/io_090/"
done

echo "Campaign 3 complete."
