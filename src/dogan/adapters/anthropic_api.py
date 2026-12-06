"""Anthropic Messages API adapter via the official `anthropic` SDK (optional extra).

Install with:  uv pip install 'dogan-benchmark[anthropic]'  (or `pip install anthropic`).
Credentials are resolved by the SDK (ANTHROPIC_API_KEY, ANTHROPIC_AUTH_TOKEN or an
`ant auth login` profile); DOGAN never reads or logs them.

Measurement choices (documented, deliberate):
- No server-side refusal fallbacks. A fallback would let a *different* model answer
  and silently contaminate the measurement; refusals are recorded as their own outcome.
- No sampling parameters (temperature etc.): current Claude models reject them.
- `effort` is passed through `output_config` when set, so it is part of the recorded
  system configuration (S = model, harness, category; protocol §1).
"""

from __future__ import annotations

import time
from typing import Any

from dogan.adapters.base import ChatReply


class AnthropicClient:
    def __init__(self, model: str = "claude-opus-5-5", max_output_tokens: int = 16000,
                 effort: str | None = None, client: Any = None) -> None:
        if client is None:
            try:
                import anthropic
            except ImportError as exc:  # optional dependency
                raise ImportError("install the 'anthropic' extra to use AnthropicClient") from exc
            client = anthropic.Anthropic()
        self._client = client
        self.model, self.max_output_tokens, self.effort = model, max_output_tokens, effort
        self.spec = f"anthropic:{model}" + (f"@effort={effort}" if effort else "")

    def chat(self, messages: list[dict[str, str]]) -> ChatReply:
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        turns = [{"role": m["role"], "content": m["content"]}
                 for m in messages if m["role"] in ("user", "assistant")]
        kwargs: dict[str, Any] = {"model": self.model, "max_tokens": self.max_output_tokens,
                                  "messages": turns}
        if system:
            kwargs["system"] = system
        if self.effort:
            kwargs["output_config"] = {"effort": self.effort}
        t0 = time.monotonic()
        resp = self._client.messages.create(**kwargs)
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        return ChatReply(text=text, prompt_tokens=resp.usage.input_tokens,
                         output_tokens=resp.usage.output_tokens,
                         wall_seconds=time.monotonic() - t0,
                         refused=resp.stop_reason == "refusal")
