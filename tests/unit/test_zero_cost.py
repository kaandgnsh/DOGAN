import json
import os
import urllib.error

import pytest

from dogan.adapters.base import ChatReply
from dogan.adapters.zero_cost import (
    QuotaExhausted,
    ZeroCostClient,
    ZeroCostViolation,
    confirm,
    read_key,
)

REG = {"providers": [
    {"id": "safe", "base_url": "https://x.invalid/v1", "key_env": "SAFE_KEY",
     "trains_on_inputs": False,
     "models": [{"model_id": "m", "status": "candidate",
                 "limits": {"rpm": None, "rpd": 2, "tpm": None, "tpd": 1000}}]},
    {"id": "trains", "base_url": "https://y.invalid/v1", "key_env": "T_KEY",
     "trains_on_inputs": True,
     "models": [{"model_id": "m", "status": "candidate",
                 "limits": {"rpm": None, "rpd": 10, "tpm": None, "tpd": None}}]},
]}


class Fake:
    def __init__(self, fail=None):
        self.fail, self.calls = fail, 0

    def chat(self, messages):
        self.calls += 1
        if self.fail:
            raise urllib.error.HTTPError("u", self.fail, "quota", {}, None)
        return ChatReply("ok", 10, 5, 0.1)


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    import dogan.adapters.zero_cost as zc
    monkeypatch.setattr(zc, "load_registry", lambda path=None: REG)


def test_unconfirmed_and_unknown_models_are_refused():
    with pytest.raises(ZeroCostViolation):
        ZeroCostClient("safe", "m", registry=REG, inner=Fake())
    with pytest.raises(ZeroCostViolation):
        ZeroCostClient("nope", "m", registry=REG, inner=Fake())


def test_daily_request_cap_stops_without_fallback():
    confirm("safe", "m", "test")
    fake = Fake()
    c = ZeroCostClient("safe", "m", registry=REG, inner=fake)
    c.chat([{"role": "user", "content": "a"}])
    c.chat([{"role": "user", "content": "b"}])
    with pytest.raises(QuotaExhausted):
        c.chat([{"role": "user", "content": "c"}])
    assert fake.calls == 2 and c.spec == "free:safe/m"
    # a second client on the same day shares the persisted counter
    with pytest.raises(QuotaExhausted):
        ZeroCostClient("safe", "m", registry=REG, inner=Fake()).chat([])


def test_provider_429_and_402_mean_quota_exhausted():
    confirm("safe", "m", "test")
    for code in (429, 402):
        with pytest.raises(QuotaExhausted):
            ZeroCostClient("safe", "m", registry=REG, inner=Fake(fail=code)).chat([])


def test_private_split_never_sent_to_training_provider():
    confirm("trains", "m", "test")
    with pytest.raises(ZeroCostViolation):
        ZeroCostClient("trains", "m", split="private_test", registry=REG, inner=Fake())
    ZeroCostClient("trains", "m", split="development", registry=REG, inner=Fake())


def test_key_file_must_be_private(tmp_path, monkeypatch):
    monkeypatch.delenv("SAFE_KEY", raising=False)
    path = tmp_path / "config" / "dogan" / "keys.env"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("SAFE_KEY=abc\n")
    os.chmod(path, 0o644)
    with pytest.raises(ZeroCostViolation):
        read_key("SAFE_KEY")
    os.chmod(path, 0o600)
    assert read_key("SAFE_KEY") == "abc"


def test_real_registry_has_no_card_required_and_excludes_paid():
    import dogan.adapters.zero_cost as zc
    real = json.loads(zc.REGISTRY.read_text())
    assert all(p["card_required"] is False for p in real["providers"])
    assert {e["id"] for e in real["excluded"]} >= {"cerebras"}


def test_provider_wide_shared_cap():
    reg = {"providers": [{"id": "sh", "base_url": "https://z.invalid/v1", "key_env": "K",
                          "trains_on_inputs": False, "shared_limits": {"rpd": 2},
                          "models": [{"model_id": m, "status": "verified",
                                      "limits": {"rpm": None, "rpd": 10, "tpm": None,
                                                 "tpd": None}} for m in ("a", "b")]}]}
    import dogan.adapters.zero_cost as zc
    zc.load_registry = lambda path=None: reg  # isolated by the autouse fixture's monkeypatch
    confirm("sh", "a", "t")
    confirm("sh", "b", "t")
    ZeroCostClient("sh", "a", registry=reg, inner=Fake()).chat([])
    ZeroCostClient("sh", "b", registry=reg, inner=Fake()).chat([])
    with pytest.raises(QuotaExhausted):
        ZeroCostClient("sh", "a", registry=reg, inner=Fake()).chat([])
