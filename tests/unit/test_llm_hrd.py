import json

import pytest

from dogan.adapters.ollama import ChatReply, OllamaClient
from dogan.agents.harness import run_episode
from dogan.agents.llm_hrd import LlmHrdAgent, parse_reply
from dogan.core.types import Outcome
from dogan.universes.hrd import HiddenRuleDiscovery, run

G = HiddenRuleDiscovery()


class Scripted:
    """Fake chat client: replays fixed replies; no network."""

    def __init__(self, replies):
        self.replies = list(replies)

    def chat(self, messages):
        return ChatReply(self.replies.pop(0), 10, 5, 0.1)


def test_parse_reply():
    assert parse_reply('```json\n{"experiment": [1, 2]}\n```') == {"experiment": [1, 2]}
    assert parse_reply("no json") is None
    assert parse_reply("{bad json}") is None
    # harness v2: a valid object followed by prose with braces is still accepted
    assert parse_reply('{"done": true} then some {notes}') == {"done": True}
    assert parse_reply('thinking {not json} {"experiment": [1]}') == {"experiment": [1]}


def test_remote_host_refused_by_default():
    with pytest.raises(ValueError):
        OllamaClient("m", base_url="http://example.com:11434")
    OllamaClient("m", base_url="http://127.0.0.1:11434")


def test_oracle_script_succeeds_and_tokens_are_counted():
    inst = G.sample({"A": 3, "V": 3, "R": 1, "D": 1}, "llm")
    rules = [tuple(r) for r in inst.hidden["rules"]]
    answers = [list(run(rules, tuple(q), 3)) for q in G.queries(inst)]  # test-only oracle
    agent = LlmHrdAgent(Scripted(['{"experiment": [0,0,0]}', '{"done": true}',
                                  json.dumps({"answers": answers})]))
    res = run_episode(G, inst, agent, budget=4)
    assert res.outcome is Outcome.SUCCESS and res.experiments_used == 1
    assert agent.prompt_tokens == 30 and agent.malformed_turns == 0


def test_malformed_turns_consume_budget_and_fail_cleanly():
    inst = G.sample({"A": 3, "V": 3, "R": 1, "D": 1}, "llm2")
    agent = LlmHrdAgent(Scripted(["hello", "hello"] + ["still no json"] * 4))
    res = run_episode(G, inst, agent, budget=2)
    assert res.outcome is Outcome.INVALID_INTERFACE and agent.malformed_turns == 6


def test_isa_and_xfer_llm_agents_follow_protocol():
    from dogan.agents.isa_reference import run_isa_episode
    from dogan.agents.llm_families import LlmIsaAgent, LlmXferAgent
    from dogan.agents.xfer_reference import run_xfer_episode
    from dogan.universes.isa import AlgorithmicDiscovery
    from dogan.universes.xfer import StructuralTransfer

    isa = AlgorithmicDiscovery()
    inst = isa.sample({"K": 3, "N": 3, "P": 3}, "llm")
    names = inst.public["opcodes"]
    planted = [[names[o], d, s] for o, d, s in inst.hidden["planted"]]  # test-only oracle
    agent = LlmIsaAgent(Scripted([json.dumps({"run": {"program": planted, "inputs": [1, 2]}}),
                                  '{"done": true}', json.dumps({"program": planted})]))
    res = run_isa_episode(isa, inst, agent, budget=3)
    assert res.outcome is Outcome.SUCCESS and res.experiments_used == 1

    xf = StructuralTransfer()
    xi = xf.sample({"S": 3, "A": 2, "Dd": 1}, "llm")
    xa = LlmXferAgent(Scripted(["garbage", '{"done": true}',
                                json.dumps({"answers": xi.hidden["answers"]})]))
    xr = run_xfer_episode(xf, xi, xa, budget=2)
    assert xr.outcome is Outcome.SUCCESS and xa.malformed_turns == 1


def test_isa_v3_llm_agent_one_program_per_turn():
    from dogan.agents.isa_reference import run_isa_episode
    from dogan.agents.llm_families import LlmIsaAgent
    from dogan.universes.isa import AlgorithmicDiscoveryV3

    g = AlgorithmicDiscoveryV3()
    inst = g.sample({"K": 3, "N": 3, "O": 2}, "llm3")
    names = inst.public["opcodes"]
    p1, p2 = ([[names[o], d, s] for o, d, s in p] for p in inst.hidden["planted_all"])
    agent = LlmIsaAgent(Scripted(['{"done": true}', json.dumps({"program": p1}),
                                  "not json", json.dumps({"program": p2})]))
    res = run_isa_episode(g, inst, agent, budget=2)
    assert res.outcome is Outcome.SUCCESS and agent.malformed_turns == 1
