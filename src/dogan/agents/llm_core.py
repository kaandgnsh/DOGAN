"""Shared Core-category LLM protocol: one JSON object per turn, budgeted experiments.

Every family's LLM agent is a thin wrapper that supplies the system prompt, how one
experiment object is executed and rendered, and the final request. The loop, the
budget accounting, malformed-turn and refusal counting, and token logging live here
once, so all families are measured the same way.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from dogan.adapters.base import ChatClient

# Harness version 2 (2026-11-29): parse the FIRST complete JSON object and ignore any
# text after it. Version 1 took everything from the first "{" to the last "}", so a
# valid object followed by prose containing braces was rejected (EXP-011). Recorded
# with every episode; EXP-004 and EXP-011 used version 1.
HARNESS_VERSION = "2"
_DECODER = json.JSONDecoder()


def parse_reply(text: str) -> dict[str, Any] | None:
    """First complete JSON object in the reply, or None."""
    for m in re.finditer(r"\{", text):
        try:
            obj, _end = _DECODER.raw_decode(text, m.start())
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            return obj
    return None


@dataclass
class LlmAgentBase:
    client: ChatClient
    name: str = "llm"
    max_turns_slack: int = 3          # extra turns allowed for answer-phase format errors
    malformed_turns: int = 0
    refusals: int = 0
    prompt_tokens: int = 0
    output_tokens: int = 0
    transcript: list[dict[str, str]] = field(default_factory=list)
    #: experience shown before the episode (Adaptive category, H2/H3); empty = Core
    context_prefix: list[dict[str, str]] = field(default_factory=list)

    def _ask(self, messages: list[dict[str, str]]) -> dict[str, Any] | None:
        reply = self.client.chat(messages)
        self.prompt_tokens += reply.prompt_tokens or 0
        self.output_tokens += reply.output_tokens or 0
        if reply.refused:
            self.refusals += 1
        messages.append({"role": "assistant", "content": reply.text})
        obj = parse_reply(reply.text)
        if obj is None:
            self.malformed_turns += 1
        return obj

    def run_protocol(self, system: str, begin: str, budget: int, exp_key: str,
                     do_experiment: Callable[[Any], str], final_request: Callable[[], str],
                     answer_key: str, answer_hint: str,
                     accept: Callable[[Any], bool] = lambda v: True) -> Any:
        msgs = [{"role": "system", "content": system}, *self.context_prefix,
                {"role": "user", "content": begin}]
        used = 0
        while used < budget:
            obj = self._ask(msgs)
            if obj is not None and obj.get("done") is True:
                break
            used += 1  # malformed turns consume budget too
            if obj is None or exp_key not in obj:
                msgs.append({"role": "user",
                             "content": "Invalid reply. Reply with one JSON object."})
                continue
            msgs.append({"role": "user", "content": do_experiment(obj[exp_key])
                         + f" ({budget - used} experiments left)"})
        return self.ask_answer(msgs, final_request(), answer_key, answer_hint, accept)

    def ask_answer(self, msgs: list[dict[str, str]], request: str, answer_key: str,
                   answer_hint: str, accept: Callable[[Any], bool] = lambda v: True) -> Any:
        """One answer turn (with format-error retries); keeps the conversation in transcript."""
        msgs.append({"role": "user", "content": request})
        for _ in range(1 + self.max_turns_slack):
            obj = self._ask(msgs)
            if obj is not None and answer_key in obj and accept(obj[answer_key]):
                self.transcript = msgs
                return obj[answer_key]
            msgs.append({"role": "user", "content": f"Invalid reply. Reply {answer_hint}."})
        self.transcript = msgs
        return None  # verify() turns this into INVALID_INTERFACE
