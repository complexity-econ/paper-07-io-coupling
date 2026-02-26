#!/bin/bash
# Paper 07 — Parallel C3 + C4: uses xargs -P 12 for 12-way parallelism.
# Skips already-completed runs (checks for _terminal.csv existence).
# Safe to re-run: idempotent.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CORE_DIR="$(cd "${SCRIPT_DIR}/../../../core" && pwd)"
RESULTS_DIR="$(cd "${SCRIPT_DIR}/../results" && pwd)"
JAR="${CORE_DIR}/target/scala-3.5.2/sfc-abm.jar"
SEEDS=30
PARALLEL=12

if [[ ! -f "${JAR}" ]]; then
  echo "ERROR: JAR not found at ${JAR}. Run: cd ${CORE_DIR} && sbt assembly"
  exit 1
fi

# Ensure output dirs exist
mkdir -p "${RESULTS_DIR}/c3_bdp_phase/"{noio,io_050,io_075,io_090}
mkdir -p "${RESULTS_DIR}/c4_sectoral"

# Generate job list: variant env_vars prefix outdir
JOBFILE=$(mktemp)
trap "rm -f ${JOBFILE}" EXIT

BDP_LEVELS="0 250 500 750 1000 1250 1500 1750 2000 2250 2500 2750 3000 3250 3500 3750 4000 4250 4500 4750 5000"

for BDP in $BDP_LEVELS; do
  # noio
  prefix="c3_noio_bdp${BDP}"
  outdir="${RESULTS_DIR}/c3_bdp_phase/noio"
  if [[ ! -f "${outdir}/${prefix}_terminal.csv" ]]; then
    echo "noio|${BDP}|${prefix}|${outdir}|" >> "$JOBFILE"
  fi

  # io_050
  prefix="c3_io050_bdp${BDP}"
  outdir="${RESULTS_DIR}/c3_bdp_phase/io_050"
  if [[ ! -f "${outdir}/${prefix}_terminal.csv" ]]; then
    echo "io050|${BDP}|${prefix}|${outdir}|IO_MODE=enabled IO_SCALE=0.50" >> "$JOBFILE"
  fi

  # io_075
  prefix="c3_io075_bdp${BDP}"
  outdir="${RESULTS_DIR}/c3_bdp_phase/io_075"
  if [[ ! -f "${outdir}/${prefix}_terminal.csv" ]]; then
    echo "io075|${BDP}|${prefix}|${outdir}|IO_MODE=enabled IO_SCALE=0.75" >> "$JOBFILE"
  fi

  # io_090
  prefix="c3_io090_bdp${BDP}"
  outdir="${RESULTS_DIR}/c3_bdp_phase/io_090"
  if [[ ! -f "${outdir}/${prefix}_terminal.csv" ]]; then
    echo "io090|${BDP}|${prefix}|${outdir}|IO_MODE=enabled IO_SCALE=0.90" >> "$JOBFILE"
  fi
done

# C4: sectoral (IO_SCALE=0.85)
for BDP in 0 500 1000 2000 3000; do
  prefix="c4_io085_bdp${BDP}"
  outdir="${RESULTS_DIR}/c4_sectoral"
  if [[ ! -f "${outdir}/${prefix}_terminal.csv" ]]; then
    echo "c4|${BDP}|${prefix}|${outdir}|IO_MODE=enabled IO_SCALE=0.85" >> "$JOBFILE"
  fi
done

TOTAL=$(wc -l < "$JOBFILE" | tr -d ' ')
echo "=========================================="
echo "  Paper 07: Parallel C3 + C4"
echo "  ${TOTAL} remaining runs, P=${PARALLEL}"
echo "=========================================="

if [[ "$TOTAL" -eq 0 ]]; then
  echo "All runs already complete!"
  exit 0
fi

DONE=0
run_one() {
  local line="$1"
  local variant=$(echo "$line" | cut -d'|' -f1)
  local bdp=$(echo "$line" | cut -d'|' -f2)
  local prefix=$(echo "$line" | cut -d'|' -f3)
  local outdir=$(echo "$line" | cut -d'|' -f4)
  local envvars=$(echo "$line" | cut -d'|' -f5)

  local t0=$(date +%s)

  # Run in isolated mc subdir to avoid file collisions
  local mcdir=$(mktemp -d "${CORE_DIR}/mc_${prefix}_XXXX")
  cd "${CORE_DIR}"

  # Execute simulation
  env HH_MODE=individual ${envvars} java -jar "$JAR" "$bdp" "$SEEDS" "$prefix" pln > /dev/null 2>&1

  # Move results
  mv "mc/${prefix}_terminal.csv" "${outdir}/" 2>/dev/null || true
  mv "mc/${prefix}_timeseries.csv" "${outdir}/" 2>/dev/null || true
  mv "mc/${prefix}_hh_terminal.csv" "${outdir}/" 2>/dev/null || true
  rmdir "$mcdir" 2>/dev/null || true

  local t1=$(date +%s)
  local dt=$(( t1 - t0 ))
  echo "[$(date +%H:%M)] Done: ${prefix} (${dt}s)"
}
export -f run_one
export CORE_DIR JAR SEEDS

cat "$JOBFILE" | xargs -P "$PARALLEL" -I {} bash -c 'run_one "$@"' _ {}

echo ""
echo "All C3 + C4 runs complete."
