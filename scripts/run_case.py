#!/usr/bin/env python3
"""Monte Carlo evaluation of a case file.

Usage:
    python scripts/run_case.py cases/fukushima_2008.json [--n 200000] [--seed 0] [--out results]

Outputs (in --out/<case-stem>/):
    summary.csv, summary.md   per-measure statistics
    robust_p_sweep.csv        Omega as a function of p (central values for the rest)
    omega_hist.png            distribution of Omega per measure
    robust_p_sweep.png        robust sweep plot
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from curse_of_omission import evaluate, robust_omega, sample, bounds  # noqa: E402

TOL = 1e-9  # treat |x| < TOL as zero (floating-point noise)


def run(case_path: Path, n: int, seed: int, out_root: Path):
    case = json.loads(case_path.read_text(encoding="utf-8"))
    out = out_root / case_path.stem
    out.mkdir(parents=True, exist_ok=True)
    allow_info = case["investigation"]["enabled"]
    c = case["investigation"]["cost"]

    rows, omegas = [], {}
    for key, m in case["measures"].items():
        rng = np.random.default_rng(seed)          # same draws of shared params for every measure
        P = {k: sample(v, n, rng) for k, v in case["params"].items()}
        B, e = sample(m["B"], n, rng), sample(m["e"], n, rng)
        r = evaluate(B, e, P["L"], P["p"], P["q1"], P["q0"], c, allow_info)
        q = P["p"] * P["q1"] + (1 - P["p"]) * P["q0"]
        om = r.omega
        omegas[m["label"]] = om
        rows.append({
            "measure": m["label"],
            "act_if_ignore": r.act_if_ignore.mean(),
            "act_if_prior": r.act_if_prior.mean(),
            "benefit_cost_median": float(np.median(q * e * P["L"] / B)),
            "omega_median": float(np.median(om)),
            "omega_mean": float(om.mean()),
            "omega_p10": float(np.percentile(om, 10)),
            "omega_p90": float(np.percentile(om, 90)),
            "share_omega_positive": float((om > TOL).mean()),
            "omega_prior_mean": float(r.omega_prior.mean()),
            "inaction_regret_median": float(np.median(r.inaction_regret)),
            "share_inaction_regret_positive": float((r.inaction_regret > TOL).mean()),
            "realized_saving_median": float(np.median(e * P["L"] - B)),
        })

    with open(out / "summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

    u = case.get("units", "")
    md = [f"# {case['name']}", "", f"N = {n}, seed = {seed}, units: {u}", "",
          "| measure | act if ignore | act if prior | benefit/cost (median) | Omega median | Omega mean | Omega p10–p90 | P(Omega>0) | inaction regret (median) | realized saving (median) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r_ in rows:
        md.append(f"| {r_['measure']} | {r_['act_if_ignore']:.0%} | {r_['act_if_prior']:.0%} | "
                  f"{r_['benefit_cost_median']:.1f} | {r_['omega_median']:.2f} | {r_['omega_mean']:.2f} | "
                  f"{r_['omega_p10']:.2f}–{r_['omega_p90']:.2f} | {r_['share_omega_positive']:.0%} | "
                  f"{r_['inaction_regret_median']:.2f} | {r_['realized_saving_median']:.1f} |")

    # robust sweep over p, central values for everything else
    C = case["central"]
    p_lo, p_hi = bounds(case["params"]["p"])
    sweeps = {}
    md += ["", f"## Robust sweep over p in [{p_lo}, {p_hi}] (central values for other parameters)", "",
           "| measure | Omega min | Omega max | blameworthy (max-min) | inaction regret min | inaction regret max |",
           "|---|---|---|---|---|---|"]
    for key, cm in C["measures"].items():
        grid, om, ir = robust_omega(cm["B"], cm["e"], C["L"], C["q1"], C["q0"], p_lo, p_hi, c,
                                    allow_info, with_inaction=True)
        om = np.where(np.abs(om) < TOL, 0.0, om)
        ir = np.where(np.abs(ir) < TOL, 0.0, ir)
        label = case["measures"][key]["label"]
        sweeps[label] = (grid, om, ir)
        md.append(f"| {label} | {om.min():.2f} | {om.max():.2f} | {'yes' if om.max() > 0 else 'no'} | "
                  f"{ir.min():.2f} | {ir.max():.2f} |")
    with open(out / "robust_p_sweep.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["measure", "p", "omega", "inaction_regret"])
        for label, (g, o, i) in sweeps.items():
            w.writerows((label, a, b, d) for a, b, d in zip(g, o, i))
    (out / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    _plots(omegas, sweeps, out, u)
    print("\n".join(md))
    print(f"\nWritten to {out}/")


def _plots(omegas, sweeps, out, unit):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; skipping plots")
        return
    fig, ax = plt.subplots(figsize=(7, 4))
    hi = max(np.percentile(v, 99) for v in omegas.values())
    bins = np.linspace(0, hi, 60)
    for label, v in omegas.items():
        ax.hist(v[v > TOL], bins=bins, histtype="step", linewidth=1.6,
                label=f"{label} (P(Ω>0)={np.mean(v > TOL):.0%})")
    ax.set_xlabel(f"Omission regret Ω ({unit})")
    ax.set_ylabel("count (Ω>0 only)")
    ax.set_title("Distribution of Ω")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "omega_hist.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    for i, (label, (g, o, ir)) in enumerate(sweeps.items()):
        color = f"C{i}"
        ax.plot(g, o, linewidth=2, color=color, label=f"{label}: Ω")
        ax.plot(g, ir, linewidth=1.4, linestyle="--", color=color, label=f"{label}: inaction regret")
    ax.axhline(0, color="grey", linewidth=0.8)
    ax.set_xlabel("p  (credibility of the uncertain factor X)")
    ax.set_ylabel(unit)
    ax.set_title("Robust sweep over p (central values)")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(out / "robust_p_sweep.png", dpi=150)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case", type=Path)
    ap.add_argument("--n", type=int, default=200_000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path, default=Path("results"))
    a = ap.parse_args()
    run(a.case, a.n, a.seed, a.out)


if __name__ == "__main__":
    main()
