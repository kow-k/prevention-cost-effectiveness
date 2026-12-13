import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from curse_of_omission.dynamic import DynamicProblem, Measure, annual_rate  # noqa: E402

FUKU = dict(L=40, q1=0.075, q0=0.003, T=30)
MEAS = [Measure("seawall", 0.15, 0.35), Measure("power", 0.05, 0.70)]


def test_annual_rate_roundtrip():
    lam = annual_rate(0.2, 30)
    assert 1 - (1 - lam) ** 30 == pytest.approx(0.2)


def test_protected_cost_static_limit():
    P = DynamicProblem([Measure("x", 20, 0.6)], L=100, q1=0.4, q0=0.1, T=30, r=0.0)
    for p in (0.0, 0.3, 1.0):
        qbar = p * 0.4 + (1 - p) * 0.1
        assert P.protected_cost(p, frozenset([0])) == pytest.approx(qbar * 0.4 * 100)
        assert P.protected_cost(p, frozenset()) == pytest.approx(qbar * 100)


def test_static_threshold_matches_closed_form():
    B, e, L, q1, q0 = 20, 1.0, 100, 0.4, 0.1
    P = DynamicProblem([Measure("x", B, e)], L=L, q1=q1, q0=q0, T=30, r=0.0, mu=0.0)
    assert P.static_threshold(0) == pytest.approx((B / (e * L) - q0) / (q1 - q0))


def test_dynamic_equals_static_without_learning():
    """mu = 0, r = 0: waiting only shortens exposure, so the t=0 threshold equals the static one."""
    P = DynamicProblem(MEAS, r=0.0, mu=0.0, **FUKU)
    P.solve()
    pw = frozenset([1])
    p_dyn, contiguous = P.thresholds(0, S=pw)[0]
    assert contiguous
    assert p_dyn == pytest.approx(P.static_threshold(0, base=pw), abs=1.5 / (P.n_grid - 1))


def test_combined_effectiveness():
    P = DynamicProblem(MEAS, **FUKU)
    assert P.e_of(frozenset([0, 1])) == pytest.approx(1 - 0.65 * 0.30)


@pytest.mark.parametrize("mu", [0.0, 0.33])
def test_option_value_nonnegative(mu):
    P = DynamicProblem(MEAS, r=0.02, mu=mu, **FUKU)
    P.solve()
    for p in np.linspace(0, 1, 11):
        V0 = P.value(p)
        _, static = P.now_or_never(p)
        assert V0 <= static + 1e-9
        assert V0 <= P.protected_cost(p, frozenset()) + 1e-9


def test_information_never_hurts():
    vals = []
    for mu in (0.0, 0.1, 0.33, 1.0):
        P = DynamicProblem(MEAS, r=0.02, mu=mu, **FUKU)
        P.solve()
        vals.append(P.V[0, 0])
    for a, b in zip(vals, vals[1:]):
        assert (b <= a + 1e-9).all()


def test_cheap_hazard_agnostic_measure_installed_immediately():
    P = DynamicProblem(MEAS, r=0.02, mu=1.0, **FUKU)
    P.solve()
    for p in (0.0, 0.2, 0.5, 0.8, 1.0):
        assert 1 in P.first_action(p)


# ----------------------------------------------------------------- hazard models
from curse_of_omission.dynamic import Renewal, bpt_cdf  # noqa: E402

REN = Renewal(mean_recurrence=800, aperiodicity=0.24, elapsed_at_t0=1139, site_fraction=0.5)
SMALL = dict(n_grid=401, n_wgrid=21)


def test_bpt_cdf_matches_inverse_gaussian():
    stats = pytest.importorskip("scipy.stats")
    m, a = 800.0, 0.24
    ig = stats.invgauss(mu=a ** 2, scale=m / a ** 2)       # mean m, coefficient of variation a
    for t in (300, 800, 1139, 2000):
        assert bpt_cdf(t, m, a) == pytest.approx(ig.cdf(t), rel=1e-9)


def test_renewal_horizon_probability_definition():
    R = Renewal(800, 0.24, 1139, 1.0)
    S0 = 1 - bpt_cdf(1139, 800, 0.24)
    S30 = 1 - bpt_cdf(1169, 800, 0.24)
    assert R.horizon_probability(30) == pytest.approx(1 - S30 / S0)


def test_w0_zero_is_exactly_the_poisson_model():
    a = DynamicProblem(MEAS, r=0.02, mu=0.33, **FUKU)
    b = DynamicProblem(MEAS, r=0.02, mu=0.33, renewal=REN, w0=0.0, **FUKU)
    a.solve()
    b.solve()
    np.testing.assert_allclose(a.V, b.V, atol=1e-12)


def test_renewal_overdue_raises_risk_but_irregular_recurrence_lowers_it():
    qP = 0.075
    assert REN.horizon_probability(30) > qP                              # overdue, regular (alpha = 0.24)
    irregular = Renewal(800, 0.5, 1139, 0.5)
    assert irregular.horizon_probability(30) < qP                        # alpha = 0.5: hazard plateaus low


def test_both_survival_effects_coexist():
    """A quiet year lowers belief in X and in the (higher-hazard) renewal model,
    while the renewal hazard itself keeps rising."""
    P = DynamicProblem(MEAS, renewal=REN, w0=0.5, **FUKU, **SMALL)
    p1, w1 = P.survive_update(np.array(0.5), 0, np.array(0.5))
    assert float(p1) < 0.5 and float(w1) < 0.5
    assert P.lamR[-1] > P.lamR[0]


@pytest.mark.parametrize("w0", [1.0, 0.5])
def test_option_value_nonnegative_renewal_and_mixture(w0):
    P = DynamicProblem(MEAS, r=0.02, mu=0.33, renewal=REN, w0=w0, **FUKU, **SMALL)
    P.solve()
    for p in np.linspace(0, 1, 11):
        V0 = P.value(p)
        assert V0 <= P.now_or_never(p)[1] + 1e-9
        assert V0 <= P.protected_cost(p, frozenset()) + 1e-9


def test_renewal_static_threshold_lower_than_poisson():
    pw = frozenset([1])
    a = DynamicProblem(MEAS, **FUKU)
    b = DynamicProblem(MEAS, renewal=REN, w0=1.0, **FUKU)
    assert b.static_threshold(0, base=pw) < a.static_threshold(0, base=pw)
