from dogan.agents.xfer_reference import (
    StateMergeLearner,
    TableLearner,
    TransferLearner,
    run_xfer_episode,
)
from dogan.core.types import Outcome
from dogan.universes.xfer import StructuralTransfer

G = StructuralTransfer()
P = {"S": 3, "A": 2, "Dd": 1}


def test_table_learner_solves_with_rich_budget():
    inst = G.sample(P, "tl")
    res = run_xfer_episode(G, inst, TableLearner(), budget=2 ** 8)
    assert res.outcome is Outcome.SUCCESS


def test_transfer_beats_control_with_small_budget():
    wins_same = wins_other = 0
    for i in range(10):
        learn, same, other = G.sample_triple(P, f"tr{i}")
        prior = TableLearner()
        run_xfer_episode(G, learn, prior, budget=2 ** 8)
        assert prior.model is not None
        wins_same += run_xfer_episode(G, same, TransferLearner(prior.model, "s"), 6).outcome \
            is Outcome.SUCCESS
        wins_other += run_xfer_episode(G, other, TransferLearner(prior.model, "o"), 6).outcome \
            is Outcome.SUCCESS
    assert wins_same >= 7 and wins_other <= 3


def test_majority_baseline_answers_one_label():
    from dogan.agents.xfer_reference import MajorityLabel
    inst = G.sample(P, "maj")
    res = run_xfer_episode(G, inst, MajorityLabel("m"), budget=4)
    assert res.experiments_used == 4 and res.outcome in (Outcome.SUCCESS, Outcome.FAIL)


def test_state_merge_preserves_observed_outputs_and_respects_budget():
    observed = {}

    def observe(seq):
        outputs = ["odd" if seq[:i].count("toggle") % 2 else "even"
                   for i in range(1, len(seq) + 1)]
        observed[tuple(seq)] = outputs[-1]
        return outputs

    extras = [["toggle"] * 6, ["toggle", "wait"] * 3]
    predictions = StateMergeLearner().solve(
        {"actions": ["toggle", "wait"], "labels": ["even", "odd"]},
        8, observe, lambda: [list(seq) for seq in observed] + extras,
    )
    assert len(observed) == 8
    assert predictions == list(observed.values()) + ["even", "odd"]
