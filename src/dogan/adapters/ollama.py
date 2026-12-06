"""Ollama chat adapter (M07). Standard library only, local-only by default.

Every call returns the text plus provider-reported token usage; DOGAN logs
usage from the provider, never from the model's own claims (protocol §1).
Remote hosts are refused unless `allow_remote=True` (directive §21:
local runs are offline; nothing leaves the machine by default).
"""

from __future__ import annotations

import json
import urllib.request
from typing import Any
from urllib.parse import urlparse

from dogan.adapters.base import ChatReply

__all__ = ["LOCAL_HOSTS", "ChatReply", "OllamaClient"]

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


class OllamaClient:
    def __init__(self, model: str, base_url: str = "http://127.0.0.1:11434",
                 temperature: float = 0.0, seed: int = 0, num_ctx: int = 8192,
                 max_output_tokens: int = 1024, allow_remote: bool = False,
                 timeout: float = 600.0, think: bool = False) -> None:
        host = urlparse(base_url).hostname or ""
        if host not in LOCAL_HOSTS and not allow_remote:
            raise ValueError(f"refusing non-local Ollama host {host!r} (allow_remote=False)")
        self.model, self.base_url, self.timeout = model, base_url.rstrip("/"), timeout
        self.think = think  # reasoning mode is part of the system identity (H6), so it is in spec
        self.spec = f"ollama:{model}@think={'on' if think else 'off'}"
        if think and max_output_tokens == 1024:
            max_output_tokens = 8192  # reasoning tokens share the output budget; 1024 truncates
        self.options = {"temperature": temperature, "seed": seed, "num_ctx": num_ctx,
                        "num_predict": max_output_tokens}

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        req = urllib.request.Request(self.base_url + path, data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            out: dict[str, Any] = json.loads(resp.read())
            return out

    def list_models(self) -> list[str]:
        with urllib.request.urlopen(self.base_url + "/api/tags", timeout=10) as resp:
            return sorted(m["name"] for m in json.loads(resp.read())["models"])

    def chat(self, messages: list[dict[str, str]]) -> ChatReply:
        data = self._post("/api/chat", {"model": self.model, "messages": messages,
                                        "stream": False, "options": self.options,
                                        "think": self.think})
        ns = data.get("total_duration")
        return ChatReply(text=data.get("message", {}).get("content", ""),
                         prompt_tokens=data.get("prompt_eval_count"),
                         output_tokens=data.get("eval_count"),
                         wall_seconds=ns / 1e9 if isinstance(ns, int) else None)
