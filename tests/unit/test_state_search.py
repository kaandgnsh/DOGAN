from collections import Counter
from itertools import product

from dogan.agents.harness import run_episode
from dogan.agents.hrd_reference import StateSearch, _rule_space
from dogan.core.types import Outcome
from dogan.universes.hrd import HiddenRuleDiscovery, run

G = HiddenRuleDiscovery()


def brute_votes(obs, queries, a, v, max_len):
    """Reference: enumerate every program, shortest consistent length, vote counts."""
    rules = _rule_space(a, v)
    for length in range(max_len + 1):
        votes = [Counter() for _ in queries]
        found = False
        for prog in product(rules, repeat=length):
            if all(run(list(prog), x, v) == y for x, y in obs):
                found = True
                for i, q in enumerate(queries):
                    votes[i][run(list(prog), q, v)] += 1
        if found:
            return length, votes
    return None, None


def test_state_merge_equals_brute_force_votes():
    for seed in ("a", "b", "c"):
        inst = G.sample({"A": 3, "V": 2, "R": 2, "D": 2}, seed)
        rules = [tuple(r) for r in inst.hidden["rules"]]
        obs = [(x, run(rules, x, 2)) for x in [(0, 0, 0), (1, 0, 1), (1, 1, 0)]]
        queries = [tuple(q) for q in G.queries(inst)]
        length, votes = brute_votes(obs, queries, 3, 2, 2)
        # replicate StateSearch's internal frontier on the same observations
        start = tuple(x for x, _ in obs) + tuple(queries)
        frontier = {start: 1}
        for _ in range(length):
            nxt = {}
            for s, c in frontier.items():
                for r in _rule_space(3, 2):
                    ns = tuple(run([r], x, 2) for x in s)
                    nxt[ns] = nxt.get(ns, 0) + c
            frontier = nxt
        target = tuple(y for _, y in obs)
        merged = [Counter() for _ in queries]
        for s, c in frontier.items():
            if s[:len(obs)] == target:
                for i, out in enumerate(s[len(obs):]):
                    merged[i][out] += c
        assert merged == votes


def test_state_search_handles_r4_at_realistic_budget():
    # budget 8: few tracked vectors, so prefixes merge heavily (~3k states vs 72^4 programs).
    # At exhaustive budgets (all 81 inputs tracked) merging stops helping: see EXP-006 notes.
    inst = G.sample({"A": 4, "V": 3, "R": 4, "D": 1}, "t4")
    agent = StateSearch("x", max_len=4)
    res = run_episode(G, inst, agent, budget=8)
    assert res.outcome is Outcome.SUCCESS
    assert agent.states_expanded < 20_000


def test_inverse_step_undoes_rule():
    from itertools import product

    from dogan.agents.hrd_reference import _inverse_step
    for rule in [(0, 1, 2, 1), (2, 0, 1, 2), (1, 2, 0, 1)]:
        for x in product(range(3), repeat=3):
            assert _inverse_step(rule, run([rule], x, 3), 3) == x


def test_mitm_finds_consistent_program_and_solves_r4():
    from dogan.agents.hrd_reference import MeetInTheMiddleSearch
    inst = G.sample({"A": 4, "V": 3, "R": 4, "D": 2}, "mitm")
    agent = MeetInTheMiddleSearch("x", max_len=4)
    res = run_episode(G, inst, agent, budget=16)
    assert not agent.exhausted
    assert res.outcome in (Outcome.SUCCESS, Outcome.FAIL)
    # with exhaustive data a consistent program must reproduce the true function
    full = MeetInTheMiddleSearch("y", max_len=4)
    assert run_episode(G, inst, full, budget=81).outcome is Outcome.SUCCESS
