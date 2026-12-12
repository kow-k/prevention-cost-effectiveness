import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from prevention_ce import (evaluate, robust_omega, omission_responsibility,  # noqa: E402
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
