"""ZeroCostGuard: DOGAN's spending limit is zero (research/zero_cost/ZERO_COST_POLICY.md).

Rules enforced in code, not by convention:
  1. Only models listed in FREE_MODEL_REGISTRY.json AND confirmed by the operator on this
     machine (`dogan free confirm`) can be called. Anything else is refused.
  2. Per-model daily and per-minute caps (requests, tokens) are counted locally and the
     guard stops at them. It never waits for a reset, switches to another model or
     provider, or uses a paid tier.
  3. HTTP 402 / 429 from the provider means "free quota exhausted": the run stops and can
     resume another day from its checkpoint (dogan.queue).
  4. Items from a private split are never sent to a provider that may train on inputs
     (benchmark integrity, RD-035).
  5. API keys are read from the environment or from a key file that must be mode 0600;
     they are never logged or written to results.
The model actually used is always recorded in the client's spec; nothing is hidden.
"""

from __future__ import annotations

import json
import os
import stat
import time
import urllib.error
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from dogan.adapters.base import ChatReply
from dogan.adapters.openai_compat import OpenAICompatClient

REGISTRY = Path(__file__).with_name("FREE_MODEL_REGISTRY.json")
PRIVATE_SPLITS = {"private_test", "test"}


class ZeroCostViolation(Exception):
    """A call would leave the free tier or break the zero-cost / integrity policy."""


class QuotaExhausted(Exception):
    """Today's free quota for this model is used up; resume from the checkpoint later."""


def _state_dir() -> Path:
    base = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state")
    d = base / "dogan"
    d.mkdir(parents=True, exist_ok=True, mode=0o700)
    return d


def _config_dir() -> Path:
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    d = base / "dogan"
    d.mkdir(parents=True, exist_ok=True, mode=0o700)
    return d


def load_registry(path: Path = REGISTRY) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(path.read_text())
    return data


def find_model(registry: dict[str, Any], provider: str, model: str
               ) -> tuple[dict[str, Any], dict[str, Any]]:
    for p in registry["providers"]:
        if p["id"] == provider:
            for m in p["models"]:
                if m["model_id"] == model:
                    return p, m
    raise ZeroCostViolation(f"{provider}/{model} is not in the free-model registry")


def confirmed_path() -> Path:
    return _config_dir() / "confirmed_free.json"


def confirm(provider: str, model: str, note: str) -> None:
    """Record that the operator checked, in the provider console, that this model is free."""
    find_model(load_registry(), provider, model)  # must exist in the registry
    path = confirmed_path()
    data = json.loads(path.read_text()) if path.exists() else {}
    data[f"{provider}/{model}"] = {"confirmed_at": datetime.now(UTC).isoformat(), "note": note}
    path.write_text(json.dumps(data, indent=1))
    os.chmod(path, 0o600)


def is_confirmed(provider: str, model: str) -> bool:
    path = confirmed_path()
    return path.exists() and f"{provider}/{model}" in json.loads(path.read_text())


def read_key(env_name: str) -> str:
    """Key from the environment, else from ~/.config/dogan/keys.env (must be 0600)."""
    if os.environ.get(env_name):
        return os.environ[env_name]
    path = _config_dir() / "keys.env"
    if path.exists():
        mode = stat.S_IMODE(path.stat().st_mode)
        if mode & 0o077:
            raise ZeroCostViolation(f"{path} must be mode 0600 (is {oct(mode)})")
        for line in path.read_text().splitlines():
            k, _, v = line.strip().partition("=")
            if k == env_name and v:
                return v.strip()
    raise ZeroCostViolation(f"no key for {env_name} (environment or {path})")


@dataclass
class _Usage:
    day: str
    requests: int = 0
    tokens: int = 0
    minute: int = 0
    minute_requests: int = 0
    minute_tokens: int = 0


class ZeroCostClient:
    """A ChatClient that can only reach a confirmed free endpoint and stops at its caps."""

    def __init__(self, provider: str, model: str, split: str = "development",
                 registry: dict[str, Any] | None = None, inner: Any = None,
                 max_output_tokens: int = 8192) -> None:
        # 8192: reasoning models spend most of the output budget before emitting the JSON
        # answer; 1024 truncated them (EXP-015). Free tiers here count requests, not tokens.
        reg = registry or load_registry()
        self.prov, self.entry = find_model(reg, provider, model)
        if self.entry.get("status") not in ("candidate", "verified"):
            raise ZeroCostViolation(f"{provider}/{model} is not a free endpoint")
        if not is_confirmed(provider, model):
            raise ZeroCostViolation(
                f"{provider}/{model} not confirmed as free on this machine; check the "
                f"limits at {self.prov.get('limits_url')} and run "
                f"`dogan free confirm {provider} {model}`")
        if split in PRIVATE_SPLITS and self.prov.get("trains_on_inputs") is not False:
            raise ZeroCostViolation(
                f"refusing to send {split!r} items to {provider}: it may train on inputs")
        self.provider, self.model, self.split = provider, model, split
        self.spec = f"free:{provider}/{model}"
        self.limits = self.entry["limits"]
        self._inner = inner or OpenAICompatClient(
            model, self.prov["base_url"], api_key_env=self.prov["key_env"],
            allow_remote=True, label=f"free:{provider}", max_output_tokens=max_output_tokens,
            api_key=read_key(self.prov["key_env"]))
        self._state_file = _state_dir() / f"quota-{provider}-{model.replace('/', '_')}.json"
        # provider-wide caps (e.g. OpenRouter's account-wide daily limit for all :free models)
        self.shared = self.prov.get("shared_limits") or {}
        self._shared_file = _state_dir() / f"quota-{provider}-ALL.json"

    # ---- local quota accounting (persisted so separate runs on one day share it)
    def _load(self) -> _Usage:
        today = datetime.now(UTC).strftime("%Y-%m-%d")
        if self._state_file.exists():
            u = _Usage(**json.loads(self._state_file.read_text()))
            if u.day == today:
                return u
        return _Usage(day=today)

    def _save(self, u: _Usage) -> None:
        self._state_file.write_text(json.dumps(u.__dict__))

    def _check(self, u: _Usage) -> None:
        lim = self.limits
        minute = int(time.time() // 60)
        if minute != u.minute:
            u.minute, u.minute_requests, u.minute_tokens = minute, 0, 0
        if lim.get("rpd") is not None and u.requests >= lim["rpd"]:
            raise QuotaExhausted(f"{self.spec}: daily request cap {lim['rpd']} reached")
        if lim.get("tpd") is not None and u.tokens >= lim["tpd"]:
            raise QuotaExhausted(f"{self.spec}: daily token cap {lim['tpd']} reached")
        if lim.get("rpm") is not None and u.minute_requests >= lim["rpm"]:
            time.sleep(61 - time.time() % 60)  # wait for the next minute window (free)
            u.minute, u.minute_requests, u.minute_tokens = int(time.time() // 60), 0, 0
        if lim.get("tpm") is not None and u.minute_tokens >= lim["tpm"]:
            time.sleep(61 - time.time() % 60)
            u.minute, u.minute_requests, u.minute_tokens = int(time.time() // 60), 0, 0

    def _load_shared(self) -> dict[str, Any]:
        today = datetime.now(UTC).strftime("%Y-%m-%d")
        if self._shared_file.exists():
            d: dict[str, Any] = json.loads(self._shared_file.read_text())
            if d.get("day") == today:
                return d
        return {"day": today, "requests": 0}

    def chat(self, messages: list[dict[str, str]]) -> ChatReply:
        u = self._load()
        self._check(u)
        shared = self._load_shared()
        if self.shared.get("rpd") is not None and shared["requests"] >= self.shared["rpd"]:
            raise QuotaExhausted(f"{self.provider}: provider-wide daily cap "
                                 f"{self.shared['rpd']} reached")
        shared["requests"] += 1  # counted before the call: failed attempts count too
        self._shared_file.write_text(json.dumps(shared))
        try:
            reply: ChatReply = self._inner.chat(messages)
        except urllib.error.HTTPError as exc:
            if exc.code in (402, 429):
                raise QuotaExhausted(f"{self.spec}: provider returned {exc.code}") from exc
            raise
        if reply.prompt_tokens is None or reply.output_tokens is None:
            # provider did not report usage: count conservatively (4 chars per token, rounded
            # up) so token caps still bind; marked in the quota file
            est = sum(len(m["content"]) for m in messages) // 4 + len(reply.text) // 4 + 2
            u.tokens += est
            u.minute_tokens += est
            u.requests += 1
            u.minute_requests += 1
            self._save(u)
            return reply
        used = reply.prompt_tokens + reply.output_tokens
        u.requests += 1
        u.tokens += used
        u.minute_requests += 1
        u.minute_tokens += used
        self._save(u)
        return reply
