"""Core of the omission-regret model.

Notation (see docs/model.md):
    B   cost of a precautionary measure
    e   effectiveness = P(harm avoided | hazard occurs, measure in place)
    L   loss if harm occurs
    X   an uncertain factor (e.g. "the 2002 long-term tsunami evaluation is valid")
    p   prior probability that X holds
    q1  P(hazard | X holds),  q0 = P(hazard | X does not hold)
    c   cost of investigating X (perfect information assumed)

Three decision policies are compared:
    ignore  : decide as if p = 0 (X is treated as non-existent)
    prior   : decide with the prior-weighted hazard probability q = p*q1 + (1-p)*q0
    info    : pay c, learn X, then decide

Omega (omission regret) = R_ignore - min(R_prior, R_info), where every R is the
*true* expected cost (evaluated with p, not with the assumption used to decide).
Generalised Hand rule: not considering X is negligent iff Omega > 0.

All functions are vectorised: scalars or numpy arrays of equal shape work.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from math import factorial

import numpy as np


def _cost_act(B, e, q, L):
    return B + q * (1 - e) * L


def _cost_none(q, L):
    return q * L


def _decide(B, e, q, L):
    """True where taking the measure is cheaper in expectation (under hazard prob. q)."""
    return _cost_act(B, e, q, L) < _cost_none(q, L)


@dataclass
class PolicyResult:
    act_if_ignore: np.ndarray
    act_if_prior: np.ndarray
    R_ignore: np.ndarray
    R_prior: np.ndarray
    R_info: np.ndarray
    omega: np.ndarray          # regret of ignoring vs best of (prior, info)
    omega_prior: np.ndarray    # regret of ignoring vs prior only (no investigation)
    R_none: np.ndarray         # true expected cost of doing nothing
    inaction_regret: np.ndarray  # R_none - best: cost of the status quo, whatever the reasoning


def evaluate(B, e, L, p, q1, q0, c=0.0, allow_info=True) -> PolicyResult:
    B, e, L, p, q1, q0 = map(np.asarray, (B, e, L, p, q1, q0))
    q = p * q1 + (1 - p) * q0

    act_ign = _decide(B, e, q0, L)
    R_ign = np.where(act_ign, _cost_act(B, e, q, L), _cost_none(q, L))

    act_pr = _decide(B, e, q, L)
    R_pr = np.minimum(_cost_act(B, e, q, L), _cost_none(q, L))

    R_inf = (p * np.minimum(_cost_act(B, e, q1, L), _cost_none(q1, L))
             + (1 - p) * np.minimum(_cost_act(B, e, q0, L), _cost_none(q0, L)) + c)
    best = np.minimum(R_pr, R_inf) if allow_info else R_pr

    R_none = _cost_none(q, L)
    return PolicyResult(act_ign, act_pr, R_ign, R_pr, R_inf,
                        omega=R_ign - best, omega_prior=R_ign - R_pr,
                        R_none=R_none, inaction_regret=R_none - best)


def decompose(B, e, L, p, q1, q0, c=0.0, allow_info=True):
    """Closed-form decomposition (docs/formulation.md, Proposition 2).

    With x^+ = max(x, 0) and qbar = p*q1 + (1-p)*q0:
        Omega_prior = (qbar*e*L - B)^+ * 1[q0*e*L <= B] + (B - qbar*e*L)^+ * 1[q0*e*L > B]
        EVPI        = p*(q1*e*L - B)^+ + (1-p)*(q0*e*L - B)^+ - (qbar*e*L - B)^+
        Omega       = Omega_prior + (EVPI - c)^+            (allow_info=True)
        Inaction    = (qbar*e*L - B)^+ + (EVPI - c)^+
    Returns a dict of numpy arrays; must agree with evaluate().
    """
    B, e, L, p, q1, q0 = map(np.asarray, (B, e, L, p, q1, q0))
    pos = lambda x: np.maximum(x, 0.0)  # noqa: E731
    qbar = p * q1 + (1 - p) * q0
    g = qbar * e * L - B
    d0 = q0 * e * L > B
    omega_prior = np.where(d0, pos(-g), pos(g))
    evpi = p * pos(q1 * e * L - B) + (1 - p) * pos(q0 * e * L - B) - pos(g)
    niv = pos(evpi - c) if allow_info else np.zeros_like(evpi)
    return dict(qbar=qbar, omega_prior=omega_prior, evpi=evpi,
                omega=omega_prior + niv, inaction_regret=pos(g) + niv)


def robust_omega(B, e, L, q1, q0, p_lo, p_hi, c=0.0, allow_info=True, n_grid=101,
                 with_inaction=False):
    """Max-min view when p has no point estimate: Omega over a grid of p in [p_lo, p_hi].

    Returns (p_grid, omega_grid) or, with with_inaction=True,
    (p_grid, omega_grid, inaction_regret_grid). The omission is blameworthy under
    the robust criterion iff max(omega_grid) > 0.
    """
    grid = np.linspace(p_lo, p_hi, n_grid)
    r = evaluate(B, e, L, grid, q1, q0, c, allow_info)
    if with_inaction:
        return grid, r.omega, r.inaction_regret
    return grid, r.omega


def liability_per_event(omega, p_harm):
    """Ex-post liability F that makes expected liability equal Omega: F = Omega / P(harm)."""
    return np.asarray(omega) / np.asarray(p_harm)


def private_incentive(omega, share, horizon_ok, consider_cost):
    """Does an agent bearing `share` of the loss consider X?  s * Omega * [T <= H] > K."""
    return share * np.asarray(omega) * np.asarray(horizon_ok, dtype=float) > consider_cost


# ---------------------------------------------------------------- responsibility

def responsibility_degree(k: int) -> float:
    """Chockler-Halpern degree of responsibility: 1/(k+1), k = minimal number of
    other changes needed to make this agent's action pivotal."""
    return 1.0 / (k + 1)


def omission_responsibility(n_agents: int, structure: str) -> float:
    """Responsibility of each of n agents who *all* omitted to consider X.

    serial   : the factor reaches the decision only if every agent passes it on
               -> all n must change, k = n-1, responsibility 1/n
    parallel : any single agent raising it is enough
               -> each agent alone is pivotal, k = 0, responsibility 1
    """
    if structure == "serial":
        return responsibility_degree(n_agents - 1)
    if structure == "parallel":
        return responsibility_degree(0)
    raise ValueError("structure must be 'serial' or 'parallel'")


def shapley(value_fn, players):
    """Exact Shapley values for a small cooperative game (value_fn: frozenset -> float)."""
    n = len(players)
    phi = {i: 0.0 for i in players}
    for i in players:
        others = [j for j in players if j != i]
        for r in range(n):
            for S in combinations(others, r):
                S = frozenset(S)
                w = factorial(len(S)) * factorial(n - len(S) - 1) / factorial(n)
                phi[i] += w * (value_fn(S | {i}) - value_fn(S))
    return phi
