#!/usr/bin/env bash
# Reproduce the checked deterministic results in an isolated work directory.
# Usage: scripts/reproduce.sh [--full] [--python <interpreter>]
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
full=false
python_path=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --full) full=true; shift ;;
    --python)
      [[ $# -ge 2 ]] || { echo '--python requires an interpreter' >&2; exit 2; }
      python_path=$(command -v "$2")
      [[ "$python_path" = /* ]] || python_path="$PWD/$python_path"
      shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done
REPRO_TMP=$(mktemp -d)
trap 'rm -rf -- "$REPRO_TMP"' EXIT
REPRO_WORK="$REPRO_TMP/work"
mkdir -p "$REPRO_WORK"
for entry in LICENSE NOTICE README.md README.tr.md EXPERIMENT_REGISTRY.md pyproject.toml uv.lock src scripts tests protocols research paper; do
  cp -R -- "$ROOT/$entry" "$REPRO_WORK/"
done
cd "$REPRO_WORK"
RES=research/experiments/results
CANONICAL="$ROOT/$RES"
export PYTHONPATH="$REPRO_WORK/src"
if [[ -n "$python_path" ]]; then
  PYTHON=("$python_path")
else
  export UV_PROJECT_ENVIRONMENT="$REPRO_WORK/.venv"
  uv sync -q --locked --group dev
  PYTHON=(uv run -q --locked --no-sync python)
fi
run() { "${PYTHON[@]}" "$@"; }
echo "== tests, lint, types"
run -m pytest
run -m ruff check src tests scripts
run -m mypy
echo "== EXP-000"
run scripts/lcb_threshold_power.py >/dev/null
check() {
  local name=$1
  shift
  rm -f -- "$RES/$name"
  run "$@" >/dev/null
  run -I scripts/compare_results.py "$CANONICAL/$name" "$RES/$name"
  echo "   $name: reproduced"
}
check_stdout() {
  local name=$1
  shift
  run "$@" >"$REPRO_TMP/$name"
  run -I scripts/compare_results.py "$CANONICAL/$name" "$REPRO_TMP/$name"
  echo "   $name: reproduced"
}
echo "== EXP-003 / 003b / 005 (reference agents, deterministic)"
check EXP-003.csv scripts/hrd_reference_pilot.py
check EXP-003b.csv scripts/hrd_reference_pilot.py --length-ladder
check EXP-005.json scripts/exp003b_frontier.py
echo "== EXP-009 (xfer transfer machinery)"
check EXP-009.csv scripts/xfer_transfer_pilot.py
echo "== EXP-017/018/019 (xfer reference gate and replication)"
run scripts/exp017_xfer_gate.py --out-dir "$REPRO_TMP/xfer"
run scripts/exp017_xfer_gate.py --out-dir "$REPRO_TMP/xfer" --state-merge
run scripts/exp017_xfer_gate.py --out-dir "$REPRO_TMP/xfer" --replicate
for id in EXP-017 EXP-018 EXP-019; do
  for ext in csv json; do
    cmp "$CANONICAL/$id.$ext" "$REPRO_TMP/xfer/$id.$ext"
    echo "   $id.$ext: reproduced"
  done
done
echo "== EXP-020 (ISA adversarial verifier audit)"
run scripts/exp020_isa_verifier.py --out-dir "$REPRO_TMP/isa"
cmp "$CANONICAL/EXP-020.json" "$REPRO_TMP/isa/EXP-020.json"
echo "   EXP-020.json: reproduced"
echo "== EXP-021/022 (C4 monotonicity and ISA near misses)"
run scripts/exp021_monotonicity.py --out-dir "$REPRO_TMP/audit"
run scripts/exp022_isa_near_misses.py --out-dir "$REPRO_TMP/audit"
for id in EXP-021 EXP-022; do
  cmp "$CANONICAL/$id.json" "$REPRO_TMP/audit/$id.json"
  echo "   $id.json: reproduced"
done
echo "== EXP-024 (H4 reliability comparison)"
run scripts/exp024_isa_h4.py --out-dir "$REPRO_TMP/audit"
for ext in csv json; do
  cmp "$CANONICAL/EXP-024.$ext" "$REPRO_TMP/audit/EXP-024.$ext"
  echo "   EXP-024.$ext: reproduced"
done
echo "== EXP-025/026 (H2 split controls)"
run scripts/exp025_h2_control.py --out-dir "$REPRO_TMP/audit"
run scripts/exp025_h2_control.py --out-dir "$REPRO_TMP/audit" --replicate
for id in EXP-025 EXP-026; do
  for ext in csv json; do
    cmp "$CANONICAL/$id.$ext" "$REPRO_TMP/audit/$id.$ext"
    echo "   $id.$ext: reproduced"
  done
done
echo "== EXP-028/029 (HRD distinctness and xfer monotonicity)"
run scripts/exp028_hrd_distinctness.py --out-dir "$REPRO_TMP/audit"
run scripts/exp029_xfer_monotonicity.py --out-dir "$REPRO_TMP/audit"
echo "== EXP-030/031 (structural feature coverage)"
run scripts/exp030_size_axes.py --out-dir "$REPRO_TMP/audit"
run scripts/exp030_size_axes.py --out-dir "$REPRO_TMP/audit" --follow-up
echo "== EXP-033 (ISA size-axis diagnostic)"
run scripts/exp033_isa_diagnostic.py --out-dir "$REPRO_TMP/audit"
echo "== EXP-034 (archived model-result audit, no provider calls)"
run scripts/exp034_model_audit.py --out-dir "$REPRO_TMP/audit"
cmp "$CANONICAL/EXP-034.json" "$REPRO_TMP/audit/EXP-034.json"
echo "   EXP-034.json: reproduced"
for id in EXP-028 EXP-029 EXP-030 EXP-031 EXP-033; do
  for ext in csv json; do
    cmp "$CANONICAL/$id.$ext" "$REPRO_TMP/audit/$id.$ext"
    echo "   $id.$ext: reproduced"
  done
done
if $full; then
  echo "== EXP-035 (larger HRD depth replication)"
  run scripts/exp030_size_axes.py --depth-replication --out-dir "$REPRO_TMP/audit"
  for ext in csv json; do
    cmp "$CANONICAL/EXP-035.$ext" "$REPRO_TMP/audit/EXP-035.$ext"
    echo "   EXP-035.$ext: reproduced"
  done
  echo "== EXP-032 (ISA v4 negative control)"
  run scripts/exp032_isa_negative_control.py --out-dir "$REPRO_TMP/audit"
  cmp "$CANONICAL/EXP-032.json" "$REPRO_TMP/audit/EXP-032.json"
  echo "   EXP-032.json: reproduced"
  echo "== EXP-023 (H9 ranking)"
  run scripts/exp023_isa_rank.py --out-dir "$REPRO_TMP/audit"
  for ext in csv json; do
    cmp "$CANONICAL/EXP-023.$ext" "$REPRO_TMP/audit/EXP-023.$ext"
    echo "   EXP-023.$ext: reproduced"
  done
  echo "== EXP-003-A4, EXP-006 (minutes)"
  check EXP-003-A4.csv scripts/hrd_reference_pilot.py --A 4
  check EXP-003-wide.csv scripts/hrd_reference_pilot.py --A 4 --wide
  check EXP-006-frontier.json scripts/exp003b_frontier.py --wide
  echo "== EXP-006b, EXP-007, EXP-008 (about 1 h)"
  check EXP-003-mitm.csv scripts/hrd_reference_pilot.py --A 4 --mitm
  check EXP-006b-frontier.json scripts/exp006b_frontier.py
  check EXP-007.csv scripts/isa_reference_pilot.py
  check EXP-008.csv scripts/isa_reference_pilot.py --v2
  check EXP-008-frontier.json scripts/exp008_frontier.py
  check EXP-013.csv scripts/isa_reference_pilot.py --v4
  check EXP-013-frontier.json scripts/exp013_frontier.py
  check EXP-013b.csv scripts/isa_reference_pilot.py --v4b
  check EXP-013b-frontier.json scripts/exp013_frontier.py --b
  echo "== EXP-010 acceptance checks"
  check_stdout EXP-010-acceptance.json scripts/acceptance_checks.py
  echo "== SIM-001/002/003 (about 1 h)"
  check_stdout SIM-001.json scripts/sim001_frontier_recovery.py
  check_stdout SIM-002.json scripts/sim001_frontier_recovery.py --sim002
  check SIM-003.json scripts/sim003_intervals.py
fi
echo "OK: all selected outputs reproduced."
