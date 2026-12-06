"""Build a chat client from a model spec string. One place, all providers.

    ollama:<model>[@think]              local Ollama (default http://127.0.0.1:11434);
                                        "@think" enables the model's reasoning mode
    anthropic:<model>[@<effort>]        Anthropic Messages API (official SDK)
    openai:<model>                      api.openai.com, key from OPENAI_API_KEY
    openai-compat:<base_url>#<model>    any OpenAI-compatible server; key from
                                        DOGAN_API_KEY if set (else no auth)
    free:<provider>/<model>             a confirmed free endpoint through ZeroCostGuard
                                        (dogan/adapters/FREE_MODEL_REGISTRY.json)

Remote providers require allow_remote=True: the caller must have told the operator
that prompts and answers will be sent to a third party, and may cost money.
"""

from __future__ import annotations

import os

from dogan.adapters.anthropic_api import AnthropicClient
from dogan.adapters.base import ChatClient
from dogan.adapters.ollama import OllamaClient
from dogan.adapters.openai_compat import OpenAICompatClient

REMOTE_KINDS = {"anthropic", "openai", "free"}


def make_client(spec: str, allow_remote: bool = False, split: str = "development"
                ) -> ChatClient:
    kind, _, rest = spec.partition(":")
    if not rest:
        raise ValueError(f"bad model spec {spec!r}; expected <provider>:<model>")
    if kind in REMOTE_KINDS and not allow_remote:
        raise ValueError(f"{kind} is a remote provider: pass allow_remote=True explicitly")
    if kind == "free":
        from dogan.adapters.zero_cost import ZeroCostClient
        provider, _, model = rest.partition("/")
        return ZeroCostClient(provider, model, split=split)
    if kind == "ollama":
        model, _, opt = rest.partition("@")
        if opt not in ("", "think"):
            raise ValueError(f"unknown ollama option {opt!r}")
        return OllamaClient(model, think=opt == "think")
    if kind == "anthropic":
        model, _, effort = rest.partition("@")
        return AnthropicClient(model, effort=effort or None)
    if kind == "openai":
        return OpenAICompatClient(rest, "https://api.openai.com/v1", api_key_env="OPENAI_API_KEY",
                                  allow_remote=True, label="openai")
    if kind == "openai-compat":
        base, sep, model = rest.rpartition("#")
        if not sep:
            raise ValueError("openai-compat spec needs <base_url>#<model>")
        key_env = "DOGAN_API_KEY" if os.environ.get("DOGAN_API_KEY") else None
        return OpenAICompatClient(model, base, api_key_env=key_env, allow_remote=allow_remote)
    raise ValueError(f"unknown provider {kind!r}")
