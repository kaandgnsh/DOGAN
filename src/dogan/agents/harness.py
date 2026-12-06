"""Minimal episode runner for `hrd`: enforces the experiment budget and logs usage.

The harness, not the agent, counts experiments (protocol §1: usage is
logged, not trusted from the system). Malformed experiments consume budget
and are counted separately.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from dogan.core.types import Instance, Outcome
from dogan.universes.hrd import HiddenRuleDiscovery


class HrdAgent(Protocol):
    name: str

    def solve(self, public: dict[str, Any], budget: int, experiment: Any,
              get_queries: Any) -> Any: ...


@dataclass(frozen=True)
class EpisodeResult:
    instance_id: str
    agent: str
    outcome: Outcome
    experiments_used: int
    malformed_experiments: int
    budget: int
    distinct_experiments: int = 0  # RD-037: budget spent on repeated inputs = used - distinct


class BudgetExceeded(Exception):
    pass


def run_episode(gen: HiddenRuleDiscovery, inst: Instance, agent: HrdAgent,
                budget: int) -> EpisodeResult:
    used = malformed = 0
    phase = {"queries_released": False}
    distinct: set[str] = set()

    def experiment(x: Any) -> tuple[int, ...] | None:
        nonlocal used, malformed
        if phase["queries_released"]:
            raise BudgetExceeded("experiments are closed once queries are released")
        if used >= budget:
            raise BudgetExceeded("experiment budget exhausted")
        used += 1
        distinct.add(repr(x))
        y = gen.observe(inst, x)
        if y is None:
            malformed += 1
        return y

    def get_queries() -> list[list[int]]:
        phase["queries_released"] = True
        return gen.queries(inst)

    try:
        answer = agent.solve(dict(inst.public), budget, experiment, get_queries)
        outcome = gen.verify(inst, answer)
    except BudgetExceeded:
        outcome = Outcome.INVALID_INTERFACE
    return EpisodeResult(inst.instance_id, agent.name, outcome, used, malformed, budget,
                         len(distinct))
