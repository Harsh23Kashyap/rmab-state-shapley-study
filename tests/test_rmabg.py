import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import rmabg  # noqa: E402


@pytest.mark.parametrize("reward", rmabg.REWARDS)
def test_pessimistic_shapley_matches_enumeration(reward):
    inst = rmabg.make_instance(3, 6, reward)
    fast = rmabg.shapley_pessimistic(inst, 3)
    slow = rmabg.shapley_pessimistic(inst, 3, brute_force=True)
    assert np.allclose(fast, slow)


def test_shapley_equals_value_for_linear_reward():
    inst = rmabg.make_instance(1, 6, "linear")
    assert np.allclose(rmabg.shapley_pessimistic(inst, 3), inst["m"])


def test_transition_ordering_from_appendix_a():
    P = rmabg.make_instance(5, 200, "max")["P"]
    assert (P[:, 0, 0] <= 0.25).all()
    assert (P[:, 1, 0] >= P[:, 0, 0]).all() and (P[:, 0, 1] >= P[:, 0, 0]).all()
    assert (P[:, 1, 1] >= np.maximum(P[:, 1, 0], P[:, 0, 1])).all()


def test_whittle_index_makes_arm_indifferent():
    inst = rmabg.make_instance(2, 4, "linear")
    bonus = np.stack([np.zeros(4), inst["m"]], 1)
    for s in (0, 1):
        lam = rmabg.whittle_index(inst["P"], bonus, 4, 0.9, np.full(4, s))
        r = np.zeros((4, 2, 2))
        r[:, 1, :] += 0.25
        r[:, :, 1] += bonus
        q = rmabg._q_values(inst["P"], r, lam, 0.9)
        assert np.allclose(q[:, s, 0], q[:, s, 1], atol=1e-6)


def test_policies_respect_budget():
    inst = rmabg.make_instance(0, 10, "subset")
    state = np.array([1, 0] * 5)
    for name in rmabg.POLICIES:
        pol = rmabg.Policy(name, inst, 5, rng=np.random.default_rng(0))
        assert pol.act(state).sum() == 5


def test_common_random_numbers_make_cells_repeatable():
    a = rmabg.run_cell(4, 0, "max", horizon=10)
    b = rmabg.run_cell(4, 0, "max", horizon=10)
    assert a["discounted"] == b["discounted"]


def test_divergence_is_none_for_identical_policies():
    inst = rmabg.make_instance(0, 10, "linear")
    u = np.random.default_rng(0).uniform(size=(20, 10))
    assert rmabg.first_divergence(inst, "shapley_whittle", "state_shapley_whittle", 5, np.ones(10, int), u) is None


def test_runner_refuses_existing_output(tmp_path):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
    import run_primary
    out = tmp_path / "linear.jsonl"
    out.write_text("")
    with pytest.raises(FileExistsError):
        run_primary.worker("linear", str(out))


def test_analysis_verdicts():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
    import analyze
    base = {"discordant_seeds": 18, "half_width": 0.004}
    assert analyze.verdict({**base, "ci95": [0.001, 0.009]}) == "state-conditioned better"
    assert analyze.verdict({**base, "ci95": [-0.004, 0.004]}) == "tie"
    assert analyze.verdict({**base, "discordant_seeds": 3, "ci95": [0.001, 0.009]}) == "inconclusive"
