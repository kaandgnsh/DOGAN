#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ $# != 1 || $1 != --yes ]]; then
  echo 'Sends generated development puzzles and model replies to OpenRouter (free endpoint).' >&2
  echo 'Usage: uv run --offline bash scripts/q2_openrouter.sh --yes' >&2
  exit 3
fi

model='free:openrouter/nvidia/nemotron-3-ultra-550b-a55b:free'
results=research/experiments/results
common=(run --family hrd --model "$model" --param V=3 --param D=1
        --budget 8 --split development --allow-remote --yes)

dogan "${common[@]}" --param A=3 --param R=2 --items 3 --seed-prefix q1-canary-hrd \
  --out "$results/EXP-016-canary-$(date -u +%F).jsonl"
for r in 1 2 3 4 5; do
  dogan "${common[@]}" --param A=4 --param "R=$r" --items 10 --seed-prefix "q2-hrd-r$r" \
    --out "$results/EXP-016-hrd-r$r.jsonl"
done
