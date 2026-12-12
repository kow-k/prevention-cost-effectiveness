"""Optimal stopping version of the model: *when* to take precautions while learning about X.

Discrete time t = 0, ..., T-1 (years). See docs/dynamic.md for the formulation.

Hypotheses about the hazard:
    X and Poisson   : constant yearly hazard lamP (from q1)               -- memoryless
    X and renewal   : yearly hazard lamR(t) from a BPT renewal process,   -- quasi-periodic
                      rising with the time elapsed since the last event
    not X           : constant yearly hazard lam0 (from q0)

State:   p = P(X | history),  w = P(renewal | X, history),  and the set S of installed measures.
Each period:
  1. choose a set A of additional measures to install now (pay sum of B), S <- S | A
  2. the hazard occurs with probability h = p*lamX(t, w) + (1-p)*lam0,
     lamX = (1-w)*lamP + w*lamR(t); if it does, the loss (1 - e_S)*L is incurred and the problem ends
  3. otherwise (p, w) are updated by Bayes for "no event this year"
  4. with probability mu the truth of X is revealed (p -> 1 or 0)
Terminal value V_T = 0.  Discount factor beta = 1/(1 + r).

Survival therefore pushes beliefs in two directions that coexist:
  * p (belief in X) goes *down* slightly         -- "nothing happened, so it won't" (premise-reinforcing)
  * lamR(t) goes *up* under the renewal model     -- "it is overdue"               (premise-weakening)
and w tracks which of the two hazard models the record supports.

hazard="poisson" (w0 = 0) reproduces the original memoryless model exactly.
The static model of docs/formulation.md is the special case
mu = 0, r = 0, Poisson, decision allowed only at t = 0 ("now or never").
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from math import erfc, exp, sqrt

import numpy as np


# ------------------------------------------------------------------ hazard models

def annual_rate(q, T):
    """Per-period hazard probability lam such that 1 - (1 - lam)**T = q."""
    return 1.0 - (1.0 - np.asarray(q, dtype=float)) ** (1.0 / T)


def _Phi(x):
    return 0.5 * erfc(-x / sqrt(2.0))


def bpt_cdf(t, mean, alpha):
    """CDF of the Brownian Passage Time (inverse Gaussian) distribution
    with mean recurrence `mean` and aperiodicity (coefficient of variation) `alpha`."""
    if t <= 0:
        return 0.0
    a, b = sqrt(t / mean), sqrt(mean / t)
    u1, u2 = (a - b) / alpha, (a + b) / alpha
    return _Phi(u1) + exp(2.0 / alpha ** 2) * _Phi(-u2)


@dataclass
class Renewal:
    """BPT renewal hazard for the hazard *given X*.

    mean_recurrence : mean interval between events (years)
    aperiodicity    : BPT alpha (coefficient of variation); 0.24 is the HERP default
    elapsed_at_t0   : years since the last event at the decision point
    site_fraction   : probability that an event of this type hits the site hard enough
    """
    mean_recurrence: float
    aperiodicity: float
    elapsed_at_t0: float
    site_fraction: float = 1.0

    def yearly(self, T):
        """lamR[t] = site_fraction * P(event in year t | no event since the last one), t = 0..T-1."""
        out = np.empty(T)
        for t in range(T):
            a = self.elapsed_at_t0 + t
            Fa, Fb = bpt_cdf(a, self.mean_recurrence, self.aperiodicity), \
                bpt_cdf(a + 1, self.mean_recurrence, self.aperiodicity)
            out[t] = self.site_fraction * (Fb - Fa) / max(1.0 - Fa, 1e-300)
        return out

    def horizon_probability(self, T):
        """P(at least one site-hitting event within T years | survival to t0)."""
        return 1.0 - float(np.prod(1.0 - self.yearly(T)))


# ------------------------------------------------------------------ model

def _subsets(n):
    return [frozenset(c) for r in range(n + 1) for c in combinations(range(n), r)]


@dataclass
class Measure:
    name: str
    B: float
    e: float


@dataclass
class DynamicProblem:
    measures: list
    L: float
    q1: float
    q0: float
    T: int = 30
    r: float = 0.0
    mu: float = 0.0
    n_grid: int = 2001
    renewal: Renewal | None = None
    w0: float = 0.0          # prior P(renewal | X); 0 = Poisson only, 1 = renewal only
    n_wgrid: int = 51        # grid for w when 0 < w0 < 1

    def __post_init__(self):
        self.lamP = float(annual_rate(self.q1, self.T))
        self.lam1 = self.lamP                           # backward-compatible name
        self.lam0 = float(annual_rate(self.q0, self.T))
        if self.w0 > 0 and self.renewal is None:
            raise ValueError("w0 > 0 requires a Renewal specification")
        self.lamR = self.renewal.yearly(self.T) if self.renewal else np.full(self.T, self.lamP)
        self.beta = 1.0 / (1.0 + self.r)
        self.grid = np.linspace(0.0, 1.0, self.n_grid)
        self.mixture = 0.0 < self.w0 < 1.0
        self.wgrid = np.linspace(0.0, 1.0, self.n_wgrid) if self.mixture else np.array([float(self.w0)])
        self.states = _subsets(len(self.measures))
        self.index = {s: i for i, s in enumerate(self.states)}

    # -------------------------------------------------------------- primitives
    def e_of(self, S):
        """Combined effectiveness, failures independent: 1 - prod(1 - e_m)."""
        prod = 1.0
        for m in S:
            prod *= 1.0 - self.measures[m].e
        return 1.0 - prod

    def B_of(self, A):
        return sum(self.measures[m].B for m in A)

    def lamX(self, t, w):
        return (1.0 - w) * self.lamP + w * self.lamR[t]

    def hazard(self, p, t=0, w=None):
        w = self.w0 if w is None else w
        return p * self.lamX(t, w) + (1.0 - p) * self.lam0

    def survive_update(self, p, t=0, w=None):
        """Posterior (p', w') after a year without the hazard."""
        w = self.w0 if w is None else w
        lx = self.lamX(t, w)
        num_x = p * (1.0 - lx)
        den = num_x + (1.0 - p) * (1.0 - self.lam0)
        p_new = num_x / den
        sx = (1.0 - w) * (1.0 - self.lamP) + w * (1.0 - self.lamR[t])
        w_new = np.where(sx > 0, w * (1.0 - self.lamR[t]) / np.where(sx > 0, sx, 1.0), w)
        return p_new, w_new

    def _D(self, lam_seq, e):
        """Expected discounted loss over a sequence of yearly hazards, protection e fixed."""
        lam_seq = np.asarray(lam_seq, dtype=float)
        surv = np.concatenate([[1.0], np.cumprod(1.0 - lam_seq)[:-1]])
        disc = self.beta ** np.arange(len(lam_seq))
        return float(np.sum(disc * surv * lam_seq)) * (1.0 - e) * self.L

    def protected_cost(self, p, S, t0=0, w=None):
        """Expected discounted loss from t0 to T with protection S fixed (no further decisions).
        Linear in the hypothesis probabilities p(1-w), p*w, 1-p."""
        w = self.w0 if w is None else w
        e = self.e_of(S)
        n = self.T - t0
        DP = self._D(np.full(n, self.lamP), e)
        DR = self._D(self.lamR[t0:], e)
        D0 = self._D(np.full(n, self.lam0), e)
        return p * ((1 - w) * DP + w * DR) + (1 - p) * D0

    # ------------------------------------------------------------- interpolation
    def _interp(self, Vt, pq, wq):
        """Interpolate Vt (shape (Gp, Gw)) at points (pq, wq) of equal shape."""
        Gp = self.n_grid
        x = np.clip(pq, 0.0, 1.0) * (Gp - 1)
        i0 = np.clip(np.floor(x).astype(int), 0, Gp - 2)
        fx = x - i0
        if not self.mixture:
            return (1 - fx) * Vt[i0, 0] + fx * Vt[i0 + 1, 0]
        Gw = self.n_wgrid
        y = np.clip(wq, 0.0, 1.0) * (Gw - 1)
        j0 = np.clip(np.floor(y).astype(int), 0, Gw - 2)
        fy = y - j0
        return ((1 - fx) * (1 - fy) * Vt[i0, j0] + fx * (1 - fy) * Vt[i0 + 1, j0]
                + (1 - fx) * fy * Vt[i0, j0 + 1] + fx * fy * Vt[i0 + 1, j0 + 1])

    # ------------------------------------------------------------------- solve
    def solve(self):
        """Backward induction. V[t, state, ip, iw]; policy[t, state, ip, iw] = index of the set after installing."""
        nS, Gp, Gw, T = len(self.states), self.n_grid, len(self.wgrid), self.T
        V = np.zeros((T + 1, nS, Gp, Gw))
        policy = np.zeros((T, nS, Gp, Gw), dtype=int)
        P, W = np.meshgrid(self.grid, self.wgrid, indexing="ij")
        full = frozenset(range(len(self.measures)))

        for t in range(T - 1, -1, -1):
            h = self.hazard(P, t, W)
            ps, ws = self.survive_update(P, t, W)
            cont = np.empty((nS, Gp, Gw))
            for U, iu in self.index.items():
                Vn = V[t + 1, iu]
                EV = (self.mu * (ps * self._interp(Vn, np.ones_like(ps), ws)
                                 + (1 - ps) * self._interp(Vn, np.zeros_like(ps), ws))
                      + (1 - self.mu) * self._interp(Vn, ps, ws))
                cont[iu] = h * (1 - self.e_of(U)) * self.L + self.beta * (1 - h) * EV
            for S, i in self.index.items():
                best = np.full((Gp, Gw), np.inf)
                arg = np.zeros((Gp, Gw), dtype=int)
                for r_ in range(len(full - S) + 1):
                    for A in combinations(sorted(full - S), r_):
                        U = S | frozenset(A)
                        val = self.B_of(A) + cont[self.index[U]]
                        better = val < best - 1e-15
                        best = np.where(better, val, best)
                        arg = np.where(better, self.index[U], arg)
                V[t, i] = best
                policy[t, i] = arg
        self.V, self.policy = V, policy
        return V, policy

    # --------------------------------------------------------------- summaries
    def _iw(self, w):
        w = self.w0 if w is None else w
        return int(np.argmin(np.abs(self.wgrid - w)))

    def value(self, p, t=0, S=frozenset(), w=None):
        return float(np.interp(p, self.grid, self.V[t, self.index[S], :, self._iw(w)]))

    def first_action(self, p, t=0, S=frozenset(), w=None):
        """Set installed at (t, p, w) under the optimal policy (nearest grid point)."""
        j = int(round(p * (self.n_grid - 1)))
        return self.states[self.policy[t, self.index[S], j, self._iw(w)]]

    def thresholds(self, m, S=frozenset(), w=None):
        """For each t: smallest p at which measure m is installed from state S (at belief w about the
        hazard model), and whether the install region is the interval [p*, 1] (contiguous)."""
        iw = self._iw(w)
        out = []
        for t in range(self.T):
            inst = np.array([m in self.states[k] for k in self.policy[t, self.index[S], :, iw]])
            if not inst.any():
                out.append((np.nan, True))
                continue
            j = int(np.argmax(inst))
            out.append((float(self.grid[j]), bool(inst[j:].all())))
        return out

    def now_or_never(self, p, w=None, allowed_sets=None):
        """Static policy at t=0: choose the set minimising B + expected loss with it fixed for the horizon."""
        sets = allowed_sets or self.states
        costs = {S: self.B_of(S) + self.protected_cost(p, S, w=w) for S in sets}
        S = min(costs, key=costs.get)
        return S, costs[S]

    def static_policy_cost(self, p_decide, p_true, w_decide=None, w_true=None):
        """Choose a set by now-or-never using (p_decide, w_decide), pay its expected cost at (p_true, w_true)."""
        S, _ = self.now_or_never(p_decide, w=w_decide)
        return S, self.B_of(S) + self.protected_cost(p_true, S, w=w_true)

    def static_threshold(self, m, base=frozenset(), w=None):
        """Now-or-never indifference p for adding measure m on top of `base` (cost difference linear in p)."""
        S = frozenset(base) | {m}
        a0 = self.B_of({m}) + self.protected_cost(0.0, S, w=w) - self.protected_cost(0.0, base, w=w)
        a1 = self.B_of({m}) + self.protected_cost(1.0, S, w=w) - self.protected_cost(1.0, base, w=w)
        if a0 == a1:
            return np.nan
        return a0 / (a0 - a1)   # root of (1-p)*a0 + p*a1 = 0

    def simulate(self, p0, x_true, n=20_000, seed=0, by=None, renewal_true=None):
        """Simulate the optimal policy from belief p0 (and w0) when X is in fact `x_true`
        and, if X holds, the hazard follows the renewal model iff `renewal_true`
        (default: renewal iff w0 == 1).

        Returns dict with install_time[m], loss, and P_installed_by[m] if `by` is given.
        """
        rng = np.random.default_rng(seed)
        if renewal_true is None:
            renewal_true = self.w0 >= 1.0
        M = len(self.measures)
        install = np.full((n, M), np.inf)
        loss = np.zeros(n)
        p = np.full(n, float(p0))
        w = np.full(n, float(self.w0))
        S_idx = np.zeros(n, dtype=int)
        alive = np.ones(n, dtype=bool)
        Gp = self.n_grid
        for t in range(self.T):
            j = np.clip(np.rint(p * (Gp - 1)).astype(int), 0, Gp - 1)
            k = np.array([self._iw(x) for x in w]) if self.mixture else np.zeros(n, dtype=int)
            new = self.policy[t, S_idx, j, k]
            for m in range(M):
                has_new = np.array([m in self.states[s] for s in new])
                fresh = alive & has_new & np.isinf(install[:, m])
                install[fresh, m] = t
            S_idx = np.where(alive, new, S_idx)
            lam = (self.lamR[t] if renewal_true else self.lamP) if x_true else self.lam0
            hit = alive & (rng.random(n) < lam)
            e = np.array([self.e_of(self.states[s]) for s in S_idx])
            loss[hit] = (1 - e[hit]) * self.L
            alive &= ~hit
            p_new, w_new = self.survive_update(p, t, w)
            p = np.where(alive, p_new, p)
            w = np.where(alive, w_new, w)
            rev = alive & (rng.random(n) < self.mu)
            p = np.where(rev, 1.0 if x_true else 0.0, p)
        out = {"install_time": {self.measures[m].name: install[:, m] for m in range(M)}, "loss": loss}
        if by is not None:
            out["P_installed_by"] = {self.measures[m].name: float(np.mean(install[:, m] <= by))
                                     for m in range(M)}
        return out
