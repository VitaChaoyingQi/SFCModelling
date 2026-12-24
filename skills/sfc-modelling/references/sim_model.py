"""Godley-Lavoie SIM model: a runnable SFC reference implementation.

Sectors: households, firms (production), government.
One financial asset: money (H). Fixed prices, W = 1.
The hidden/redundant equation is H_h = H_s; it is checked, not solved.

Run: python references/sim_model.py
Uses only the Python standard library.
"""

from dataclasses import dataclass, asdict
from typing import List


@dataclass
class Params:
    alpha1: float = 0.6       # propensity to consume out of disposable income
    alpha2: float = 0.4       # propensity to consume out of lagged money wealth
    theta: float = 0.2        # tax rate
    W: float = 1.0            # wage rate
    G0: float = 20.0          # baseline government spending
    H0: float = 80.0          # initial money stock at t = 0 (steady state)
    dG: float = 5.0           # temporary spending increase
    shock_start: int = 10
    shock_end: int = 14
    T: int = 60
    tol: float = 1e-12
    max_iter: int = 500


@dataclass
class Row:
    t: int
    Y: float
    C: float
    T_tax: float
    YD: float
    G: float
    Hh: float
    Hs: float
    dHh: float
    dHs: float
    hidden_residual: float
    iterations: int


def simulate(p: Params, shock: bool = True) -> List[Row]:
    """Simulate t = 0..T. Row 0 is the initial stationary state."""
    H = p.H0
    rows: List[Row] = []

    def record(t, Y, C, tax, YD, G, Hh, Hs, dHh, dHs, hidden, iters):
        rows.append(Row(t, Y, C, tax, YD, G, Hh, Hs, dHh, dHs, hidden, iters))

    # t = 0: stationary initial state
    Y0 = p.G0 / p.theta
    C0 = p.alpha1 * Y0 * (1 - p.theta) + p.alpha2 * p.H0
    T0 = p.theta * Y0
    YD0 = Y0 - T0
    # At the steady state C0 = YD0 = 80 and H_h = H_s = H0.
    record(0, Y0, C0, T0, YD0, p.G0, p.H0, p.H0, 0.0, 0.0, 0.0, 0)

    for t in range(1, p.T + 1):
        G = p.G0 + (p.dG if (shock and p.shock_start <= t <= p.shock_end) else 0.0)
        H_prev = H

        # Solve the simultaneous goods-market block Y = C + G.
        Y = Y0
        iters = 0
        for iters in range(1, p.max_iter + 1):
            tax = p.theta * Y
            YD = Y - tax
            C = p.alpha1 * YD + p.alpha2 * H_prev
            Y_new = C + G
            if abs(Y_new - Y) < p.tol:
                Y = Y_new
                break
            Y = Y_new
        else:
            raise RuntimeError(f"Solver did not converge at t={t}")

        tax = p.theta * Y
        YD = Y - tax
        C = p.alpha1 * YD + p.alpha2 * H_prev

        # Two stock-flow identities; their difference is the hidden equation.
        Hh = H_prev + (YD - C)
        Hs = H_prev + (G - tax)
        hidden = Hh - Hs  # should be zero up to solver tolerance

        # Carry Hh forward. If hidden != 0, Hh and Hs are stored separately
        # so the check exposes drift instead of silently forcing equality.
        H = Hh
        record(t, Y, C, tax, YD, G, Hh, Hs, YD - C, G - tax, hidden, iters)

    return rows


def check(rows: List[Row], p: Params) -> dict:
    """Rebuild matrices and identities from simulated data."""
    max_hidden = 0.0
    max_tfm_row = 0.0
    max_tfm_col = 0.0
    max_bsm = 0.0
    max_stock_flow = 0.0

    for i, r in enumerate(rows):
        max_hidden = max(max_hidden, abs(r.hidden_residual))

        # BSM: money row sums to zero; net worth memo equals column sums.
        money_row = r.Hh + (-r.Hs)
        max_bsm = max(max_bsm, abs(money_row), abs(r.Hh - r.Hs))

        # TFM rebuilt from flows for this period.
        tfm = {
            "Consumption": (-r.C, r.C, 0.0),
            "Gov spending": (0.0, r.G, -r.G),
            "Wages": (p.W * (r.Y / p.W), -p.W * (r.Y / p.W), 0.0),
            "Taxes": (-r.T_tax, 0.0, r.T_tax),
            "Change in money": (-r.dHh, 0.0, r.dHs),
        }
        for vals in tfm.values():
            max_tfm_row = max(max_tfm_row, abs(sum(vals)))
        for col in range(3):
            max_tfm_col = max(max_tfm_col, abs(sum(v[col] for v in tfm.values())))

        # Stock-flow identities and stock-hook law.
        prev = rows[i - 1] if i > 0 else None
        Hh_lag = p.H0 if prev is None else prev.Hh
        Hs_lag = p.H0 if prev is None else prev.Hs
        max_stock_flow = max(
            max_stock_flow,
            abs((r.Hh - Hh_lag) - (r.YD - r.C)),
            abs((r.Hs - Hs_lag) - (r.G - r.T_tax)),
            abs((r.Hh - Hh_lag) - r.dHh),
            abs((r.Hs - Hs_lag) - r.dHs),
        )

    return {
        "max_hidden": max_hidden,
        "max_tfm_row": max_tfm_row,
        "max_tfm_col": max_tfm_col,
        "max_bsm": max_bsm,
        "max_stock_flow": max_stock_flow,
    }


def main() -> None:
    p = Params()
    base = simulate(p, shock=False)
    shk = simulate(p, shock=True)

    print("SIM parameters:", asdict(p))
    print("\nBaseline selected periods")
    print(f"{'t':>3} {'Y':>9} {'C':>9} {'T':>8} {'H_h':>9} {'H_s':>9} {'hidden':>11}")
    for r in base:
        if r.t in (0, 1, 10, 30, p.T):
            print(f"{r.t:3d} {r.Y:9.4f} {r.C:9.4f} {r.T_tax:8.4f} "
                  f"{r.Hh:9.4f} {r.Hs:9.4f} {r.hidden_residual:11.2e}")

    print("\nShock selected periods (G = 25 for t = 10..14)")
    print(f"{'t':>3} {'G':>5} {'Y':>9} {'C':>9} {'T':>8} {'H_h':>9} {'H_s':>9} "
          f"{'hidden':>11} {'iters':>5}")
    for r in shk:
        if r.t in (0, 9, 10, 11, 14, 15, 20, 30, p.T):
            print(f"{r.t:3d} {r.G:5.1f} {r.Y:9.4f} {r.C:9.4f} {r.T_tax:8.4f} "
                  f"{r.Hh:9.4f} {r.Hs:9.4f} {r.hidden_residual:11.2e} {r.iterations:5d}")

    dY = [s.Y - b.Y for s, b in zip(shk, base)]
    print("\nKey results")
    print(f"  Steady state: Y* = {p.G0 / p.theta:.2f}, H* = {shk[0].Hh:.2f}")
    print(f"  Impact dY(t=10) = {dY[10]:.4f}; impact multiplier = {dY[10] / p.dG:.4f}")
    peak = max(range(len(dY)), key=lambda i: dY[i])
    print(f"  Peak dY = {dY[peak]:.4f} at t={peak}; peak multiplier = {dY[peak] / p.dG:.4f}")
    print(f"  dY(T={p.T}) = {dY[p.T]:.6f}")

    for name, rows in (("baseline", base), ("shock", shk)):
        c = check(rows, p)
        print(f"\nValidation ({name}):")
        for k, v in c.items():
            print(f"  {k:16s} {v:.3e}")
        assert c["max_hidden"] < 1e-9, "hidden equation residual too large"
        assert c["max_tfm_row"] < 1e-9, "TFM row does not sum to zero"
        assert c["max_tfm_col"] < 1e-9, "TFM column does not sum to zero"
        assert c["max_bsm"] < 1e-9, "BSM does not balance"
        assert c["max_stock_flow"] < 1e-9, "stock-flow identity fails"

    print("\nAll SFC validation checks passed.")


if __name__ == "__main__":
    main()
