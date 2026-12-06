"""Compare a re-generated result file with its committed version (used by reproduce.sh).

Ignores wall-clock fields ("seconds") and columns added to a script after the
committed run (reported, not failed). Everything else must match exactly.
Exit 0 = reproduced, 1 = differs.
"""

from __future__ import annotations

import csv
import json
import sys
from typing import Any

TIMING_KEYS = {"seconds"}


def strip_timing(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: strip_timing(v) for k, v in obj.items() if k not in TIMING_KEYS}
    if isinstance(obj, list):
        return [strip_timing(v) for v in obj]
    return obj


def main(committed: str, fresh: str) -> int:
    if committed.endswith(".csv"):
        a = list(csv.DictReader(open(committed)))
        b = list(csv.DictReader(open(fresh)))
        if len(a) != len(b):
            print(f"row count {len(a)} vs {len(b)}")
            return 1
        added = sorted(set(b[0]) - set(a[0])) if b else []
        shared = [k for k in (a[0] if a else {}) if k in (b[0] if b else {})]
        bad = sum(x[k] != y[k] for x, y in zip(a, b, strict=True) for k in shared)
        if added:
            print(f"(columns added since the committed run, not compared: {added})")
        return 1 if bad or len(shared) < len(a[0]) else 0
    return 0 if strip_timing(json.load(open(committed))) == strip_timing(json.load(open(fresh))) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
