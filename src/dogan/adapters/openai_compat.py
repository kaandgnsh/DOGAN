"""OpenAI-compatible chat-completions adapter (standard library only).

Covers any server that implements POST {base_url}/chat/completions: hosted APIs
(OpenAI, DeepSeek, Mistral, OpenRouter, Google's OpenAI-compatible endpoint, ...)
and local servers (vLLM, llama.cpp server, LM Studio, Ollama's /v1). Remote hosts
need allow_remote=True (directive §21: nothing leaves the machine by default).
The API key is read from an environment variable and never stored or logged.
"""

from __future__ import annotations

import json
import os
import time
import urllib.request
from typing import Any
from urllib.parse import urlparse

from dogan.adapters.base import ChatReply

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


class OpenAICompatClient:
    def __init__(self, model: str, base_url: str, api_key_env: str | None = None,
                 temperature: float | None = 0.0, max_output_tokens: int = 1024,
                 allow_remote: bool = False, timeout: float = 600.0, label: str = "openai-compat",
                 api_key: str | None = None) -> None:
        host = urlparse(base_url).hostname or ""
        if host not in LOCAL_HOSTS and not allow_remote:
            raise ValueError(f"refusing remote host {host!r} without allow_remote=True")
        self.model, self.base_url, self.timeout = model, base_url.rstrip("/"), timeout
        self.api_key_env, self.temperature = api_key_env, temperature
        self.max_output_tokens = max_output_tokens
        self.spec = f"{label}:{model}"
        self._api_key = api_key  # held in memory only; never logged or serialised
        if api_key is None and api_key_env and not os.environ.get(api_key_env):
            raise ValueError(f"environment variable {api_key_env} is not set")

    def chat(self, messages: list[dict[str, str]]) -> ChatReply:
        body: dict[str, Any] = {"model": self.model, "messages": messages,
                                "max_tokens": self.max_output_tokens}
        if self.temperature is not None:
            body["temperature"] = self.temperature
        headers = {"Content-Type": "application/json"}
        key = self._api_key or (os.environ.get(self.api_key_env) if self.api_key_env else None)
        if key:
            headers["Authorization"] = f"Bearer {key}"
        req = urllib.request.Request(self.base_url + "/chat/completions",
                                     data=json.dumps(body).encode(), headers=headers)
        t0 = time.monotonic()
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read())
        choice = (data.get("choices") or [{}])[0]
        usage = data.get("usage") or {}
        return ChatReply(text=(choice.get("message") or {}).get("content") or "",
                         prompt_tokens=usage.get("prompt_tokens"),
                         output_tokens=usage.get("completion_tokens"),
                         wall_seconds=time.monotonic() - t0,
                         refused=choice.get("finish_reason") == "content_filter")
