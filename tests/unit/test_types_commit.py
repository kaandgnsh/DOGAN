import os
import stat

import pytest

from dogan.core.types import Certificate, Feature, Instance
from dogan.integrity.commit import commit, new_private_seed, verify_reveal


def _inst(seed: str = "a") -> Instance:
    return Instance("g", "1", {"k": 1}, seed, {"obs": [1]}, {"rule": 2},
                    Certificate(solvable=True, method="test", n_steps_lower=1, n_steps_upper=3))


def test_instance_id_depends_only_on_identity_fields():
    a, b = _inst(), _inst()
    assert a.instance_id == b.instance_id and a.content_hash() == b.content_hash()
    assert _inst("b").instance_id != a.instance_id
    assert "rule" not in repr(a)  # hidden part never printed


def test_certificate_and_feature_validation():
    with pytest.raises(ValueError):
        Certificate(solvable=True, method="x", n_steps_lower=5, n_steps_upper=2)
    with pytest.raises(ValueError):
        Certificate(solvable=True, method="x", p_win_random=1.5)
    with pytest.raises(ValueError):
        Feature("f", "size", 3, 1)


def test_commit_reveal_roundtrip_and_tamper():
    c, nonce = commit(b"secret-seed")
    assert verify_reveal(c, b"secret-seed", nonce)
    assert not verify_reveal(c, b"secret-seee", nonce)
    assert not verify_reveal(c, b"secret-seed", bytes(32))
    with pytest.raises(ValueError):
        commit(b"x", b"short")


def test_private_seed_file_mode_and_no_overwrite(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    digest = new_private_seed("hrd-test")
    f = tmp_path / "dogan" / "private" / "hrd-test.seed"
    assert stat.S_IMODE(os.stat(f).st_mode) == 0o600
    seed_hex, nonce_hex = f.read_text().split()
    assert verify_reveal(digest, bytes.fromhex(seed_hex), bytes.fromhex(nonce_hex))
    with pytest.raises(FileExistsError):
        new_private_seed("hrd-test")
    with pytest.raises(ValueError):
        new_private_seed("../escape")


def test_published_seed_commitments_are_well_formed():
    """P1.10: the public manifest holds commitments only, never seeds."""
    import json
    from pathlib import Path
    m = json.loads((Path(__file__).resolve().parents[2] / "protocols"
                    / "PRIVATE_SEED_COMMITMENTS.json").read_text())
    labels = [c["label"] for c in m["commitments"]]
    assert len(labels) == len(set(labels)) >= 50
    for c in m["commitments"]:
        assert set(c) == {"label", "sha256_commitment", "created"}
        assert len(c["sha256_commitment"]) == 64
        int(c["sha256_commitment"], 16)
