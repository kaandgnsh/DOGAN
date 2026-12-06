"""Provider-neutral chat interface. Every model adapter returns a ChatReply."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ChatReply:
    text: str
    prompt_tokens: int | None      # provider-reported; None if the provider does not report it
    output_tokens: int | None      # provider-reported (includes hidden reasoning where billed)
    wall_seconds: float | None
    refused: bool = False          # provider-side refusal: recorded as its own outcome


class ChatClient(Protocol):
    #: stable identifier recorded in results, e.g. "anthropic:claude-opus-5-5"
    spec: str

    def chat(self, messages: list[dict[str, str]]) -> ChatReply: ...
