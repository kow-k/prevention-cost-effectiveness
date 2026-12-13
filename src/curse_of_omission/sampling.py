"""Parameter distributions specified in case files (JSON).

Supported specs:
    {"const": 0.2}
    {"dist": "uniform",    "lo": a, "hi": b}
    {"dist": "loguniform", "lo": a, "hi": b}
    {"dist": "product",    "factors": [spec, spec, ...]}
"""
from __future__ import annotations

import numpy as np


def sample(spec, n: int, rng: np.random.Generator) -> np.ndarray:
    if "const" in spec:
        return np.full(n, float(spec["const"]))
    d = spec["dist"]
    if d == "uniform":
        return rng.uniform(spec["lo"], spec["hi"], n)
    if d == "loguniform":
        return np.exp(rng.uniform(np.log(spec["lo"]), np.log(spec["hi"]), n))
    if d == "product":
        out = np.ones(n)
        for f in spec["factors"]:
            out *= sample(f, n, rng)
        return out
    raise ValueError(f"unknown distribution: {d}")


def bounds(spec):
    """(lo, hi) of a spec; used for the robust sweep over p."""
    if "const" in spec:
        return float(spec["const"]), float(spec["const"])
    if spec["dist"] in ("uniform", "loguniform"):
        return spec["lo"], spec["hi"]
    if spec["dist"] == "product":
        lo = hi = 1.0
        for f in spec["factors"]:
            a, b = bounds(f)
            lo, hi = lo * a, hi * b
        return lo, hi
    raise ValueError(spec)
