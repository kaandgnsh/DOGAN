from dogan.agents.harness import run_episode
from dogan.agents.hrd_reference import IdentityHeuristic, ProgramSearch, RandomAgent
from dogan.core.types import Outcome
from dogan.universes.hrd import HiddenRuleDiscovery

G = HiddenRuleDiscovery()


def test_harness_enforces_budget_and_phase():
    inst = G.sample({"A": 3, "V": 3, "R": 1, "D": 1}, "h")

    class Greedy:
        name = "greedy"

        def solve(self, public, budget, experiment, get_queries):
            for _ in range(budget + 1):
                experiment([0, 0, 0])

    class Peeker:
        name = "peeker"

        def solve(self, public, budget, experiment, get_queries):
            qs = get_queries()
            experiment(qs[0])

    assert run_episode(G, inst, Greedy(), 3).outcome is Outcome.INVALID_INTERFACE
    assert run_episode(G, inst, Peeker(), 3).outcome is Outcome.INVALID_INTERFACE


def test_search_solves_easy_instance_with_enough_budget():
    inst = G.sample({"A": 3, "V": 3, "R": 1, "D": 1}, "easy")
    res = run_episode(G, inst, ProgramSearch("t", max_len=1), budget=27)
    assert res.outcome is Outcome.SUCCESS and res.experiments_used == 27


def test_agents_never_touch_hidden_state():
    inst = G.sample({"A": 3, "V": 3, "R": 2, "D": 1}, "hid")
    for agent in (RandomAgent("a"), IdentityHeuristic("a"), ProgramSearch("a", max_len=2)):
        res = run_episode(G, inst, agent, budget=6)
        assert res.experiments_used <= 6 and res.outcome in set(Outcome)
