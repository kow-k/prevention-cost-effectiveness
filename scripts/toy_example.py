#!/usr/bin/env python3
"""The worked example from docs/model.md: L=100, B=20, q0=0.1, q1=0.4, p=0.3, c=2."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from curse_of_omission import (evaluate, robust_omega, liability_per_event,  # noqa: E402
                           omission_responsibility)

L, B, e, q0, q1, p, c = 100, 20, 1.0, 0.1, 0.4, 0.3, 2

r = evaluate(B, e, L, p, q1, q0, c)
print(f"R_ignore = {float(r.R_ignore):.1f}  (acts? {bool(r.act_if_ignore)})")
print(f"R_prior  = {float(r.R_prior):.1f}  (acts? {bool(r.act_if_prior)})")
print(f"R_info   = {float(r.R_info):.1f}")
print(f"Omega    = {float(r.omega):.1f}   -> negligent: {float(r.omega) > 0}")

grid, om = robust_omega(B, e, L, q1, q0, 0.1, 0.5, c)
print(f"Robust, p in [0.1, 0.5]: Omega from {om.min():.1f} to {om.max():.1f}")

p_harm = p * q1 + (1 - p) * q0
print(f"Liability per harm event F = Omega / P(harm) = {float(liability_per_event(r.omega, p_harm)):.1f}")

for s in ("serial", "parallel"):
    print(f"{s:8s}: responsibility of each of 3 omitting agents = {omission_responsibility(3, s):.2f}")
