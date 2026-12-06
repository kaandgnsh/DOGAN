"""P1.10: create private test seeds and publish only their commitments (AD-005).

    uv run --with-editable . scripts/private_seed_manifest.py create --count 50 --label v1
    uv run --with-editable . scripts/private_seed_manifest.py check

`create` writes one secret seed file per item under $XDG_DATA_HOME/dogan/private (mode
0600, never in the repository) and appends the commitments to
protocols/PRIVATE_SEED_COMMITMENTS.json, which IS public. After a result is published,
revealing a seed and nonce lets anyone check it against the public commitment, so the
private items cannot have been chosen after seeing the results.
"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from dogan.integrity.commit import new_private_seed, private_dir, verify_reveal

MANIFEST = (Path(__file__).resolve().parent.parent / "protocols"
            / "PRIVATE_SEED_COMMITMENTS.json")


def load() -> dict:
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {"commitments": []}


def create(count: int, label: str) -> None:
    data = load()
    existing = {c["label"] for c in data["commitments"]}
    made = 0
    for i in range(count):
        name = f"{label}-{i:04d}"
        if name in existing:
            continue
        digest = new_private_seed(name)
        data["commitments"].append({"label": name, "sha256_commitment": digest,
                                    "created": datetime.now(UTC).date().isoformat()})
        made += 1
    MANIFEST.write_text(json.dumps(data, indent=1) + "\n")
    print(f"created {made} private seeds; manifest has {len(data['commitments'])} commitments")


def check() -> int:
    """Every public commitment must match a local secret (on the founder's machine)."""
    bad = 0
    for c in load()["commitments"]:
        f = private_dir() / f"{c['label']}.seed"
        if not f.exists():
            print(f"missing secret for {c['label']}")
            bad += 1
            continue
        seed_hex, nonce_hex = f.read_text().split()
        if not verify_reveal(c["sha256_commitment"], bytes.fromhex(seed_hex),
                             bytes.fromhex(nonce_hex)):
            print(f"commitment mismatch for {c['label']}")
            bad += 1
    print(f"{len(load()['commitments']) - bad} commitments verified, {bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "create":
        args = sys.argv[2:]
        n = int(args[args.index("--count") + 1]) if "--count" in args else 50
        lab = args[args.index("--label") + 1] if "--label" in args else "v1"
        create(n, lab)
    elif len(sys.argv) >= 2 and sys.argv[1] == "check":
        sys.exit(check())
    else:
        print(__doc__)
