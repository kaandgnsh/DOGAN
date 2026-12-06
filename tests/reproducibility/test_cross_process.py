"""Instances must not depend on interpreter state (hash randomisation, import order)."""

import os
import subprocess
import sys

SNIPPET = (
    "from dogan.universes.hrd import HiddenRuleDiscovery as H;"
    "print(H().sample({'A':4,'V':3,'R':4,'D':3},'repro').content_hash())"
)
# Pinned 2026-11-29 for hrd v1. If this changes, hrd's version MUST be bumped.
PINNED = "ccd025b10cd9f6daef26d7c5758d961b576d796e08eebe69a4e48e11a3838fb7"


def _hash(hashseed: str) -> str:
    env = dict(os.environ, PYTHONHASHSEED=hashseed)
    return subprocess.run([sys.executable, "-c", SNIPPET], env=env, check=True,
                          capture_output=True, text=True).stdout.strip()


def test_same_bytes_across_processes_and_hash_seeds():
    hashes = {_hash(s) for s in ("0", "1", "12345")}
    assert len(hashes) == 1
    if PINNED is not None:
        assert hashes == {PINNED}


ISA_V1 = (
    "from dogan.universes.isa import AlgorithmicDiscovery as A;"
    "print(A().sample({'K':3,'N':3,'P':3},'repro').content_hash())"
)
ISA_V1_PIN = "69bc14068435fd6aff8cbd9c8f370f4b459029fb4c76b63d5e22c484fdfc9a34"  # pinned 2026-11-29


def test_isa_v1_bytes_pinned():
    env = dict(os.environ, PYTHONHASHSEED="7")
    out = subprocess.run([sys.executable, "-c", ISA_V1], env=env, check=True,
                         capture_output=True, text=True).stdout.strip()
    assert out == ISA_V1_PIN


XFER_V1 = (
    "from dogan.universes.xfer import StructuralTransfer as X;"
    "print(X().sample({'S':4,'A':2,'Dd':1},'repro').content_hash())"
)
XFER_V1_PIN = "9635ff845d315728f57154fe02048b49abda858336e6359f8e1a334df6300a48"  # 2026-11-29


def test_xfer_v1_bytes_pinned():
    out = subprocess.run([sys.executable, "-c", XFER_V1], check=True, capture_output=True,
                         text=True).stdout.strip()
    assert out == XFER_V1_PIN


ISA_V2 = (
    "from dogan.universes.isa import AlgorithmicDiscoveryV2 as A;"
    "print(A().sample({'K':3,'N':3,'O':3},'repro').content_hash())"
)
ISA_V2_PIN = "2779067248e693dee8d4ca678a207df8ccf7dbb7603f729571f45a1982f2a70e"  # 2026-11-29


def test_isa_v2_bytes_pinned():
    out = subprocess.run([sys.executable, "-c", ISA_V2], check=True, capture_output=True,
                         text=True).stdout.strip()
    assert out == ISA_V2_PIN


ISA_V3 = (
    "from dogan.universes.isa import AlgorithmicDiscoveryV3 as A;"
    "print(A().sample({'K':3,'N':3,'O':2},'repro').content_hash())"
)
ISA_V3_PIN = "9d063d1cc113b2390d34d1baa6d753497747897f327c300ae34714cdd8638643"  # 2026-11-29


def test_isa_v3_bytes_pinned():
    out = subprocess.run([sys.executable, "-c", ISA_V3], check=True, capture_output=True,
                         text=True).stdout.strip()
    assert out == ISA_V3_PIN
