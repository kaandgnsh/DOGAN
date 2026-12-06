"""LLM agent for `hrd` in the Core category: one fixed prompt, no tools (THEORY Q4).

Protocol per episode:
  1. System prompt states the task, the disclosed grammar and the budget.
  2. The model replies with one JSON object per turn:
       {"experiment": [ints]}   run one experiment (consumes budget)
       {"done": true}           end the experiment phase early
  3. The queries are then shown; the model replies {"answers": [[ints], ...]}.
A reply that is not one of these forms counts as a malformed turn: it is
recorded and, on the experiment phase, consumes budget (it cannot be used to
stall for free). The harness enforces the experiment budget.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from dogan.agents.llm_core import LlmAgentBase, parse_reply

__all__ = ["SYSTEM", "LlmHrdAgent", "parse_reply"]

SYSTEM = (
    "You are being evaluated on discovering a hidden program by experiment.\n"
    "Inputs and outputs are lists of {A} integers, each in 0..{Vm1}.\n"
    "{grammar}\n"
    "You may run up to {budget} experiments. Each turn, reply with exactly one JSON object and "
    "nothing else: {{\"experiment\": [..{A} integers..]}} to see the program's output for that "
    "input, or {{\"done\": true}} to stop experimenting. Afterwards you will receive "
    "{nq} query inputs and must reply {{\"answers\": [[..], ..]}} with the exact output for each."
)

@dataclass
class LlmHrdAgent(LlmAgentBase):
    def solve(self, public: dict[str, Any], budget: int, experiment: Any,
              get_queries: Any) -> Any:
        system = SYSTEM.format(A=public["A"], Vm1=public["V"] - 1, grammar=public["grammar"],
                               budget=budget, nq=public["n_queries"])

        def do(x: Any) -> str:
            y = experiment(x)
            return f"Output: {list(y)}" if y is not None else "Invalid input format."

        def final() -> str:
            return (f"Experiments closed. Queries: {json.dumps(get_queries())}. "
                    "Reply {\"answers\": [[..], ..]} in the same order.")

        ans = self.run_protocol(system, f"Begin. You have {budget} experiments.", budget,
                                "experiment", do, final, "answers", '{"answers": [...]}',
                                accept=lambda v: isinstance(v, list))
        return ans
