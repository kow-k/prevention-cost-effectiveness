#!/usr/bin/env python3
"""Optimal-stopping (dynamic) analysis of a case file. See docs/dynamic.md.

Usage:
    python scripts/run_dynamic.py cases/fukushima_2008.json [--model poisson|renewal|mixture|all] [--out results]

--model poisson  : memoryless hazard only (the original model; outputs keep their original file names)
--model renewal  : quasi-periodic (BPT renewal) hazard given X
--model mixture  : both, with the hazard model itself uncertain and learnt over time
--model all      : all models defined in the case, plus a comparison and a sensitivity table (default)

Reads the case's "central" values and its "dynamic" section:
    "dynamic": {
      "r": 0.02, "mu": [0, 0.1, 0.33, 1.0],
      "measures": [...], "p_eval": [0.2, 0.5, 0.8],
      "simulate": {"p0": 0.5, "x_true": true, "by": 2, "n": 20000},
      "hazard": {                                   # optional; without it only "poisson" is available
        "models": {"poisson": {"w0": 0}, "renewal": {"w0": 1}, "mixture": {"w0": 0.5}},
        "renewal": {"mean_recurrence": ..., "aperiodicity": ..., "elapsed_at_t0": ..., "site_fraction": ...},
        "sensitivity": [{"mean_recurrence": 600}, ...]   # overrides of the renewal parameters
      }
    }
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from curse_of_omission.dynamic import DynamicProblem, Measure, Renewal  # noqa: E402

RENEWAL_KEYS = ("mean_recurrence", "aperiodicity", "elapsed_at_t0", "site_fraction")


def z(x, tol=1e-9):
    """Clean up floating-point negative zeros for display."""
    return 0.0 if abs(x) < tol else x


def label_set(P, S):
    return " + ".join(P.measures[m].name for m in sorted(S)) or "(none)"


def fmt_p(x):
    return "none" if np.isnan(x) else f"{x:.3f}"


def make_renewal(spec, override=None):
    d = {k: spec[k] for k in RENEWAL_KEYS if k in spec}
    d.update(override or {})
    return Renewal(**d)


def build(case, mu, w0, renewal):
    D, C = case["dynamic"], case["central"]
    meas = [Measure(case["measures"][k]["label"], C["measures"][k]["B"], C["measures"][k]["e"])
            for k in D["measures"]]
    return DynamicProblem(meas, L=C["L"], q1=C["q1"], q0=C["q0"], T=case.get("horizon_years", 30),
                          r=D["r"], mu=mu, renewal=renewal, w0=w0)


def horizon_prob(P):
    """P(site-hitting hazard within the horizon | X) at t0 under the problem's prior w0."""
    qP = 1 - (1 - P.lamP) ** P.T
    qR = 1 - float(np.prod(1 - P.lamR))
    return (1 - P.w0) * qP + P.w0 * qR


def analyse(case, name, w0, renewal, out):
    D = case["dynamic"]
    u = case.get("units", "")
    legacy = name == "poisson"
    sfx = "" if legacy else f"_{name}"
    thr_rows, pol_rows, sim_rows, curves = [], [], [], {}
    summary = {"name": name, "w0": w0}
    meas = None
    for mu in D["mu"]:
        P = build(case, mu, w0, renewal)
        P.solve()
        meas = P.measures
        summary.setdefault("q_horizon", horizon_prob(P))
        for i, m in enumerate(meas):
            base = frozenset(j for j in range(len(meas)) if j != i)
            th = P.thresholds(i, S=base)
            st = P.static_threshold(i, base=base)
            curves[(m.name, mu)] = (np.array([x for x, _ in th]), st)
            for t, (x, contiguous) in enumerate(th):
                thr_rows.append({"model": name, "measure": m.name, "given": label_set(P, base), "mu": mu, "t": t,
                                 "p_star": x, "contiguous": contiguous, "p_star_static": st})
            summary[("p0star", m.name, mu)] = th[0][0]
            summary[("static", m.name)] = st
            summary[("immediate_from_nothing", m.name, mu)] = all(
                i in P.first_action(p) for p in np.linspace(0, 1, 11))
        for p in D["p_eval"]:
            V0 = P.value(p)
            never = P.protected_cost(p, frozenset())
            S_prior, c_prior = P.static_policy_cost(p, p)
            S_ign, c_ign = P.static_policy_cost(0.0, p)
            pol_rows.append({"model": name, "mu": mu, "p0": p,
                             "optimal_first_action": label_set(P, P.first_action(p)),
                             "V0_optimal": V0, "cost_do_nothing": never,
                             "static_prior_choice": label_set(P, S_prior), "cost_static_prior": c_prior,
                             "static_ignore_choice": label_set(P, S_ign), "cost_static_ignore": c_ign,
                             "regret_do_nothing": never - V0, "regret_static_prior": c_prior - V0,
                             "regret_static_ignore": c_ign - V0})
            summary[("regret_nothing", mu, p)] = never - V0
        if "simulate" in D:
            s = D["simulate"]
            truths = [None] if not P.mixture else [False, True]
            for rt in truths:
                sim = P.simulate(s["p0"], s["x_true"], n=s.get("n", 20_000), by=s["by"], renewal_true=rt)
                truth = ("renewal" if w0 >= 1 else "poisson") if rt is None else ("renewal" if rt else "poisson")
                sim_rows.append((mu, truth, sim["P_installed_by"]))
                summary[("sim", mu, truth)] = sim["P_installed_by"]

    for fname, rows in ((f"dynamic_thresholds{sfx}.csv", thr_rows), (f"dynamic_policy{sfx}.csv", pol_rows)):
        if legacy:   # keep the original column layout for the Poisson model
            rows = [{k: v for k, v in r.items() if k != "model"} for r in rows]
        with open(out / fname, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys())
            w.writeheader()
            w.writerows(rows)

    C = case["central"]
    title = {"poisson": "memoryless (Poisson) hazard", "renewal": "quasi-periodic (BPT renewal) hazard",
             "mixture": f"hazard model uncertain (prior P(renewal | X) = {w0})"}.get(name, name)
    md = [f"# Dynamic (optimal stopping) analysis: {case['name']}", "", f"Hazard model: **{title}**", "",
          f"Central values: q1 = {C['q1']}, q0 = {C['q0']}, L = {C['L']} {u}; horizon T = {case.get('horizon_years', 30)} "
          f"years; discount rate r = {D['r']}.", ""]
    if renewal is not None and w0 > 0:
        md += [f"Renewal: mean recurrence {renewal.mean_recurrence} yr, aperiodicity {renewal.aperiodicity}, "
               f"elapsed {renewal.elapsed_at_t0} yr, site fraction {renewal.site_fraction}.", ""]
    md += [f"P(site-hitting hazard within the horizon | X) at t0: {summary['q_horizon']:.3f}", "",
           "Measures: " + "; ".join(f"{m.name} (B = {m.B}, e = {m.e})" for m in meas), "",
           "## Thresholds at t = 0", "",
           "p*: install the measure at t = 0 iff the belief p ≥ p* (given the other measures are in place). "
           "'none' = never optimal at t = 0.", "",
           "| measure | mu | dynamic p*(t=0) | static p* (now or never) |", "|---|---|---|---|"]
    for r_ in thr_rows:
        if r_["t"] == 0:
            md.append(f"| {r_['measure']} | {r_['mu']} | {fmt_p(r_['p_star'])} | {fmt_p(r_['p_star_static'])} |")
    md += ["", "## Policies and regrets at t = 0", "",
           "| mu | p0 | optimal first action | V0 (optimal) | regret: do nothing | regret: static (prior) | regret: static (ignore X) |",
           "|---|---|---|---|---|---|---|"]
    for r_ in pol_rows:
        md.append(f"| {r_['mu']} | {r_['p0']} | {r_['optimal_first_action']} | {r_['V0_optimal']:.3f} | "
                  f"{z(r_['regret_do_nothing']):.3f} | {z(r_['regret_static_prior']):.3f} | {z(r_['regret_static_ignore']):.3f} |")
    if sim_rows:
        s = D["simulate"]
        md += ["", f"## Simulation: X {'true' if s['x_true'] else 'false'}, p0 = {s['p0']}", "",
               f"Probability that each measure has been installed by year {s['by']} under the optimal policy "
               "(construction time not modelled). 'truth' = the hazard model that actually generates events.", "",
               "| mu | truth | " + " | ".join(m.name for m in meas) + " |", "|---|---|" + "---|" * len(meas)]
        for mu, truth, d in sim_rows:
            md.append(f"| {mu} | {truth} | " + " | ".join(f"{d[m.name]:.0%}" for m in meas) + " |")
    (out / f"dynamic_summary{sfx}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    _plot(curves, meas, D["mu"], case.get("horizon_years", 30), out / f"dynamic_thresholds{sfx}.png", title)
    summary["measures"] = [m.name for m in meas]
    return summary


def compare(case, summaries, out):
    D = case["dynamic"]
    names = [s["name"] for s in summaries]
    meas = summaries[0]["measures"]
    md = [f"# Hazard-model comparison: {case['name']}", "",
          "poisson = memoryless; renewal = quasi-periodic (BPT); mixture = model uncertain, learnt over time.", "",
          "## P(site-hitting hazard within the horizon | X) at t0", "",
          "| " + " | ".join(names) + " |", "|" + "---|" * len(names),
          "| " + " | ".join(f"{s['q_horizon']:.3f}" for s in summaries) + " |", "",
          "## Dynamic thresholds p* at t = 0 (given the other measure is in place)", ""]
    for m in meas:
        md += [f"**{m}**", "", "| mu | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
        for mu in D["mu"]:
            md.append(f"| {mu} | " + " | ".join(fmt_p(s[("p0star", m, mu)]) for s in summaries) + " |")
        md.append("| static | " + " | ".join(fmt_p(s[("static", m)]) for s in summaries) + " |")
        md.append("")
    md += ["Installed immediately from nothing at every belief p (all mu):", ""]
    for m in meas:
        md.append(f"- {m}: " + ", ".join(
            f"{s['name']} = {'yes' if all(s[('immediate_from_nothing', m, mu)] for mu in D['mu']) else 'no'}"
            for s in summaries))
    md += ["", "## Regret of doing nothing (optimal policy as benchmark)", "",
           "| mu | p0 | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
    for mu in D["mu"]:
        for p in D["p_eval"]:
            md.append(f"| {mu} | {p} | " + " | ".join(f"{z(s[('regret_nothing', mu, p)]):.3f}" for s in summaries) + " |")
    if "simulate" in D:
        s0 = D["simulate"]
        md += ["", f"## Simulation: P(installed by year {s0['by']}), X true, p0 = {s0['p0']}", ""]
        for m in meas:
            md += [f"**{m}**", "", "| mu | " + " | ".join(
                f"{s['name']} (truth: {t})" for s in summaries for t in ("poisson", "renewal") if ("sim", D['mu'][0], t) in s)
                + " |"]
            cols = [(s, t) for s in summaries for t in ("poisson", "renewal") if ("sim", D["mu"][0], t) in s]
            md.append("|---|" + "---|" * len(cols))
            for mu in D["mu"]:
                md.append(f"| {mu} | " + " | ".join(f"{s[('sim', mu, t)][m]:.0%}" for s, t in cols) + " |")
            md.append("")
    (out / "dynamic_comparison.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return md


def sensitivity(case, out):
    H = case["dynamic"]["hazard"]
    sens = H.get("sensitivity", [])
    if not sens:
        return []
    D = case["dynamic"]
    mus = [m for m in D["mu"] if m in (0, 0.33)] or D["mu"][:2]
    seawall = D["measures"][0]
    label = case["measures"][seawall]["label"]
    md = ["", "## Sensitivity of the renewal model", "",
          f"Threshold p* at t = 0 for **{label}** (given the other measures), and the regret of doing nothing at p0 = 0.5.", "",
          "| renewal parameters | P(hazard in horizon \\| X) | " + " | ".join(f"p*, mu={m}" for m in mus)
          + " | " + " | ".join(f"regret do-nothing, mu={m}" for m in mus) + " |",
          "|---|---|" + "---|" * (2 * len(mus))]
    for ov in [{}] + sens:
        R = make_renewal(H["renewal"], ov)
        ps, regs, q = [], [], None
        for mu in mus:
            P = build(case, mu, 1.0, R)
            P.solve()
            q = horizon_prob(P)
            base = frozenset(range(1, len(P.measures)))
            ps.append(fmt_p(P.thresholds(0, S=base)[0][0]))
            regs.append(f"{z(P.protected_cost(0.5, frozenset()) - P.value(0.5)):.3f}")
        desc = "central" if not ov else ", ".join(f"{k} = {v}" for k, v in ov.items())
        md.append(f"| {desc} | {q:.3f} | " + " | ".join(ps) + " | " + " | ".join(regs) + " |")
    with open(out / "dynamic_comparison.md", "a", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    return md


def _plot(curves, meas, mus, T, path, title):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    fig, axes = plt.subplots(1, len(meas), figsize=(5 * len(meas), 3.9), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, m in zip(axes, meas):
        for i, mu in enumerate(mus):
            th, st = curves[(m.name, mu)]
            ax.plot(np.arange(T), th, color=f"C{i}", linewidth=2, label=f"dynamic, μ = {mu}")
        ax.axhline(st, color="black", linestyle="--", linewidth=1, label="static (now or never)")
        ax.set_title(f"{m.name}\n(given the other measure is in place)", fontsize=9)
        ax.set_xlabel("year t after decision point")
        ax.set_ylim(-0.02, 1.02)
    axes[0].set_ylabel("threshold belief p*  (install iff p ≥ p*)")
    axes[-1].legend(frameon=False, fontsize=7, loc="upper left")
    fig.suptitle(f"Hazard model: {title}", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def run(case_path: Path, out_root: Path, model: str):
    case = json.loads(case_path.read_text(encoding="utf-8"))
    out = out_root / case_path.stem
    out.mkdir(parents=True, exist_ok=True)
    H = case["dynamic"].get("hazard")
    models = H["models"] if H else {"poisson": {"w0": 0.0}}
    selected = list(models) if model == "all" else [model]
    for name in selected:
        if name not in models:
            sys.exit(f"model '{name}' is not defined in {case_path} (available: {', '.join(models)})")
    summaries = []
    for name in selected:
        w0 = float(models[name]["w0"])
        R = make_renewal(H["renewal"]) if (H and "renewal" in H) else None
        summaries.append(analyse(case, name, w0, R, out))
        print(f"[{name}] written dynamic_summary{'' if name == 'poisson' else '_' + name}.md")
    if len(summaries) > 1:
        md = compare(case, summaries, out)
        if H and model == "all":
            md += sensitivity(case, out)
        print("\n".join(md))
    print(f"\nWritten to {out}/")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case", type=Path)
    ap.add_argument("--model", default="all", help="poisson | renewal | mixture | all (default: all)")
    ap.add_argument("--out", type=Path, default=Path("results"))
    a = ap.parse_args()
    run(a.case, a.out, a.model)


if __name__ == "__main__":
    main()
