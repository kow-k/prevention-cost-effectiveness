import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from curse_of_omission import (evaluate, decompose, robust_omega, omission_responsibility,  # noqa: E402
                           shapley, sample, bounds)

TOY = dict(B=20, e=1.0, L=100, q1=0.4, q0=0.1, c=2)


def test_toy_example():
    r = evaluate(p=0.3, **TOY)
    assert float(r.R_ignore) == pytest.approx(19.0)
    assert float(r.R_prior) == pytest.approx(19.0)
    assert float(r.R_info) == pytest.approx(15.0)
    assert float(r.omega) == pytest.approx(4.0)
    assert float(r.omega_prior) == pytest.approx(0.0)   # prior alone does not flip the decision


def test_robust_range():
    grid, om = robust_omega(TOY["B"], TOY["e"], TOY["L"], TOY["q1"], TOY["q0"], 0.1, 0.5, TOY["c"])
    assert om[0] == pytest.approx(0.0)
    assert om[-1] == pytest.approx(8.0)


def test_omega_nonnegative():
    rng = np.random.default_rng(1)
    n = 10_000
    r = evaluate(rng.uniform(0, 50, n), rng.uniform(0, 1, n), 100,
                 rng.uniform(0, 1, n), rng.uniform(0, 1, n), rng.uniform(0, 0.2, n), 1.0)
    assert (r.omega >= -1e-9).all()


def test_responsibility_structures():
    assert omission_responsibility(3, "serial") == pytest.approx(1 / 3)
    assert omission_responsibility(3, "parallel") == pytest.approx(1.0)


def test_shapley_symmetric():
    players = ["scientist", "analyst", "decision_maker"]
    v_and = lambda S: 1.0 if len(S) == 3 else 0.0   # noqa: E731
    v_or = lambda S: 1.0 if len(S) > 0 else 0.0     # noqa: E731
    for v in (v_and, v_or):
        phi = shapley(v, players)
        assert all(x == pytest.approx(1 / 3) for x in phi.values())


def test_sampling_product_bounds():
    spec = {"dist": "product", "factors": [{"const": 0.2}, {"dist": "uniform", "lo": 0.25, "hi": 0.5}]}
    x = sample(spec, 1000, np.random.default_rng(0))
    lo, hi = bounds(spec)
    assert lo == pytest.approx(0.05) and hi == pytest.approx(0.10)
    assert x.min() >= lo and x.max() <= hi


@pytest.mark.parametrize("allow_info", [True, False])
def test_closed_form_matches_evaluate(allow_info):
    rng = np.random.default_rng(2)
    n = 50_000
    args = (rng.uniform(0, 50, n), rng.uniform(0, 1, n), rng.uniform(1, 200, n),
            rng.uniform(0, 1, n), rng.uniform(0, 1, n), rng.uniform(0, 1, n), rng.uniform(0, 5, n))
    r = evaluate(*args, allow_info=allow_info)
    d = decompose(*args, allow_info=allow_info)
    np.testing.assert_allclose(r.omega, d["omega"], atol=1e-9)
    np.testing.assert_allclose(r.omega_prior, d["omega_prior"], atol=1e-9)
    np.testing.assert_allclose(r.inaction_regret, d["inaction_regret"], atol=1e-9)
    assert (d["evpi"] >= -1e-12).all()                    # value of information is non-negative


def test_toy_decomposition():
    d = decompose(p=0.3, **TOY)
    assert float(d["omega_prior"]) == pytest.approx(0.0)
    assert float(d["evpi"]) == pytest.approx(6.0)
    assert float(d["omega"]) == pytest.approx(4.0)


def test_robust_max_at_candidates():
    """Omega(p) is piecewise linear, so its max over [p_lo, p_hi] lies at an endpoint or a kink."""
    B, e, L, q1, q0, c = 20, 1.0, 100, 0.4, 0.1, 2
    grid, om = robust_omega(B, e, L, q1, q0, 0.0, 1.0, c, n_grid=100_001)
    cands = [0.0, 1.0]
    for target in (B / (e * L),):                         # qbar*e*L = B
        if q1 != q0:
            cands.append((target - q0) / (q1 - q0))
    # kinks where EVPI = c: solve on fine grid by sign change
    ev = decompose(B, e, L, grid, q1, q0, c)["evpi"] - c
    cands += list(grid[np.where(np.diff(np.sign(ev)) != 0)[0]])
    cands = [x for x in cands if 0 <= x <= 1]
    best = max(float(decompose(B, e, L, x, q1, q0, c)["omega"]) for x in cands)
    assert best == pytest.approx(om.max(), abs=1e-3)
