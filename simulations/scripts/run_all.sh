#!/bin/bash
# Paper 07: Run all 4 campaigns (~2,940 sims, ~12-15 hours)
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=========================================="
echo "  Paper 07: I-O Sectoral Coupling"
echo "  4 campaigns, ~2,940 total simulations"
echo "=========================================="

bash "${SCRIPT_DIR}/run_c1_validation.sh"
bash "${SCRIPT_DIR}/run_c2_scale_sweep.sh"
bash "${SCRIPT_DIR}/run_c3_bdp_phase.sh"
bash "${SCRIPT_DIR}/run_c4_sectoral.sh"

echo ""
echo "All Paper 07 campaigns complete."
