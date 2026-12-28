"""Godley-Lavoie PC model: a runnable SFC reference implementation.

Sectors: households, firms (production), government, central bank.
Assets: money (H) and government bills (B). Fixed prices, W = 1.
The hidden/redundant equation is H_h = H_s (household money equals central-bank
money supply); it is checked after each period, not imposed as an equation.

Based on Godley and Lavoie (2012), Chapter 4, Model PC.

Run: python references/pc_model.py
Uses only the Python standard library.
"""

from dataclasses import dataclass, asdict
from typing import List


@dataclass
class Params:
    alpha1: float = 0.6       # propensity to consume out of disposable income
    alpha2: float = 0.4       # propensity to consume out of lagged wealth
    lambda0: float = 0.635    # portfolio: baseline share of bills in wealth
    lambda1: float = 5.0      # portfolio: interest sensitivity of bill demand
    lambda2: float = 0.01     # portfolio: income sensitivity of bill demand
    theta: float = 0.2        # tax rate
    G: float = 20.0           # government spending
    Rbar: float = 0.025       # policy interest rate on bills
    shock_start: int = 10
    shock_end: int = 1000     # permanent shock unless an end period is set
    dR: float = 0.01          # interest-rate shock (0.025 -> 0.035)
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
    R: float
    V: float
    Bh: float
    Bs: float
    Bcb: float
    Hh: float
    Hs: float
    dHh: float
    dHs: float
    dBh: float
    dBcb: float
    dBs: float
    hidden_residual: float
    iterations: int


def steady_state(p: Params) -> dict:
    """Analytical stationary state for the PC model (G&L 2012, Ch. 4).

    In a stationary state C = YD, dV = dB = dH = 0, and:
      V = (1 - alpha1) * YD / alpha2
      Bh = V * (lambda0 + lambda1 * R) - lambda2 * YD
      T = theta * (Y + R * Bh)
      G = T - R * Bh
    Empty money/bill levels are fixed by initial conditions (Bs = Bh + Bcb,
    Bcb = Hs = Hh).
    """
    R = p.Rbar
    # From C = YD and C = alpha1*YD + alpha2*V: V = (1-alpha1)*YD/alpha2.
    # Bh = V*(lambda0 + lambda1*R) - lambda2*YD = k*YD.
    k = (1 - p.alpha1) / p.alpha2 * (p.lambda0 + p.lambda1 * R) - p.lambda2
    # G = T - R*Bh and T = theta*(YD + T) (since Y + R*Bh = YD + T)
    # => T = theta/(1-theta) * YD; G = [theta/(1-theta) - R*k] * YD.
    coeff_g = p.theta / (1 - p.theta) - R * k
    YD = p.G / coeff_g
    T_tax = p.theta / (1 - p.theta) * YD
    V = (1 - p.alpha1) / p.alpha2 * YD
    Bh = k * YD
    Hh = V - Bh
    Y = YD + T_tax - R * Bh
    Bcb = Hh
    Bs = Bh + Bcb
    return {"Y": Y, "YD": YD, "C": YD, "T": T_tax, "V": V, "Bh": Bh,
            "Bcb": Bcb, "Bs": Bs, "Hh": Hh, "Hs": Hh}


def simulate(p: Params, shock: bool = True) -> List[Row]:
    """Simulate t = 0..T. Row 0 is the stationary initial state."""
    ss = steady_state(p)
    V, Bh, Bs, Bcb, Hh, Hs = (ss["V"], ss["Bh"], ss["Bs"], ss["Bcb"],
                              ss["Hh"], ss["Hs"])
    rows: List[Row] = []

    def record(t, Y, C, tax, YD, G, R, V, Bh, Bs, Bcb, Hh, Hs,
               dHh, dHs, dBh, dBcb, dBs, hidden, iters):
        rows.append(Row(t, Y, C, tax, YD, G, R, V, Bh, Bs, Bcb, Hh, Hs,
                        dHh, dHs, dBh, dBcb, dBs, hidden, iters))

    # t = 0: stationary initial state
    record(0, ss["Y"], ss["C"], ss["T"], ss["YD"], p.G, p.Rbar, V, Bh, Bs, Bcb,
           Hh, Hs, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0)

    for t in range(1, p.T + 1):
        G = p.G
        R = p.Rbar + (p.dR if (shock and p.shock_start <= t <= p.shock_end) else 0.0)
        V_lag, Bh_lag, Bs_lag, Bcb_lag, Hs_lag = V, Bh, Bs, Bcb, Hs

        # Solve the simultaneous block. Given lagged stocks, everything is a
        # function of Y:
        #   T = theta*(Y + R*Bh_lag), YD = Y - T + R*Bh_lag,
        #   C = alpha1*YD + alpha2*V_lag, Y = C + G.
        Y = ss["Y"] if t == 1 else rows[-1].Y
        iters = 0
        for iters in range(1, p.max_iter + 1):
            tax = p.theta * (Y + R * Bh_lag)
            YD = Y - tax + R * Bh_lag
            C = p.alpha1 * YD + p.alpha2 * V_lag
            Y_new = C + G
            if abs(Y_new - Y) < p.tol:
                Y = Y_new
                break
            Y = Y_new
        else:
            raise RuntimeError(f"Solver did not converge at t={t}")

        tax = p.theta * (Y + R * Bh_lag)
        YD = Y - tax + R * Bh_lag
        C = p.alpha1 * YD + p.alpha2 * V_lag
        V = V_lag + YD - C
        Bh = V * p.lambda0 + V * p.lambda1 * R - p.lambda2 * YD
        Hh = V - Bh
        Bs = Bs_lag + (G + R * Bs_lag) - (tax + R * Bcb_lag)
        Bcb = Bs - Bh
        Hs = Hs_lag + Bcb - Bcb_lag
        hidden = Hh - Hs  # should be zero up to solver tolerance

        record(t, Y, C, tax, YD, G, R, V, Bh, Bs, Bcb, Hh, Hs,
               Hh - rows[-1].Hh,
               Hs - Hs_lag,
               Bh - Bh_lag, Bcb - Bcb_lag, Bs - Bs_lag, hidden, iters)

    return rows


def check(rows: List[Row], p: Params) -> dict:
    """Rebuild matrices and identities from simulated data."""
    max_hidden = 0.0
    max_tfm_row = 0.0
    max_tfm_col = 0.0
    max_bsm = 0.0
    max_stock_flow = 0.0
    max_portfolio = 0.0

    for i, r in enumerate(rows):
        max_hidden = max(max_hidden, abs(r.hidden_residual))

        # BSM: money row Hh - Hs = 0; bills row Bh + Bcb - Bs = 0;
        # household net worth V = Bh + Hh; central bank net worth Bcb - Hs.
        max_bsm = max(
            max_bsm,
            abs(r.Hh - r.Hs),
            abs(r.Bh + r.Bcb - r.Bs),
            abs(r.V - (r.Bh + r.Hh)),
            abs(r.Bcb - r.Hs),
        )

        # TFM rebuilt from flows for this period.
        rlag = rows[i - 1] if i > 0 else None
        Bh_lag = r.Bh if rlag is None else rlag.Bh
        Bcb_lag = r.Bcb if rlag is None else rlag.Bcb
        int_hh = r.R * Bh_lag
        int_cb = r.R * Bcb_lag
        tfm = {
            "Consumption": (-r.C, r.C, 0.0, 0.0),
            "Government spending": (0.0, r.G, -r.G, 0.0),
            "Wages": (r.Y, -r.Y, 0.0, 0.0),
            "Taxes": (-r.T_tax, 0.0, r.T_tax, 0.0),
            "Interest on bills (HH)": (int_hh, 0.0, -int_hh, 0.0),
            "Interest on bills (CB)": (0.0, 0.0, -int_cb, int_cb),
            "CB profits to government": (0.0, 0.0, int_cb, -int_cb),
            "Change in money": (-r.dHh, 0.0, 0.0, r.dHs),
            "Change in bills": (-r.dBh, 0.0, r.dBs, -r.dBcb),
        }
        for vals in tfm.values():
            max_tfm_row = max(max_tfm_row, abs(sum(vals)))
        for col in range(4):
            max_tfm_col = max(max_tfm_col, abs(sum(v[col] for v in tfm.values())))

        # Stock-flow identities and stock-flow law.
        prev = rlag
        # V lag is the previous row's V (or steady state at t = 0)
        if prev is None:
            ss = steady_state(p)
            V_prev = ss["V"]
        else:
            V_prev = prev.V
        max_stock_flow = max(
            max_stock_flow,
            abs((r.V - V_prev) - (r.YD - r.C)),
            abs((r.Bh - Bh_lag) - r.dBh),
            abs((r.Bcb - Bcb_lag) - r.dBcb),
            abs((r.Hh - (rows[0].Hh if prev is None else prev.Hh)) - r.dHh),
            abs((r.Hs - (rows[0].Hs if prev is None else prev.Hs)) - r.dHs),
        )

        # Portfolio adding-up and bounds.
        if r.V > 0:
            max_portfolio = max(
                max_portfolio,
                abs((r.Bh + r.Hh) / r.V - 1.0),
            )
        if r.Bh < 0 or r.Hh < 0:
            max_portfolio = max(max_portfolio, float("inf"))

    return {
        "max_hidden": max_hidden,
        "max_tfm_row": max_tfm_row,
        "max_tfm_col": max_tfm_col,
        "max_bsm": max_bsm,
        "max_stock_flow": max_stock_flow,
        "max_portfolio": max_portfolio,
    }


def main() -> None:
    p = Params()
    base = simulate(p, shock=False)
    shk = simulate(p, shock=True)
    ss = steady_state(p)

    print("PC parameters:", asdict(p))
    print("\nAnalytical steady state:")
    for k, v in ss.items():
        print(f"  {k:4s} = {v:.4f}")

    print("\nBaseline selected periods")
    print(f"{'t':>3} {'Y':>9} {'C':>9} {'T':>8} {'V':>9} {'Bh':>9} "
          f"{'Hh':>9} {'Hs':>9} {'hidden':>11}")
    for r in base:
        if r.t in (0, 1, 10, 30, p.T):
            print(f"{r.t:3d} {r.Y:9.4f} {r.C:9.4f} {r.T_tax:8.4f} {r.V:9.4f} "
                  f"{r.Bh:9.4f} {r.Hh:9.4f} {r.Hs:9.4f} {r.hidden_residual:11.2e}")

    print("\nShock selected periods (Rbar = 0.035 from t = 10)")
    print(f"{'t':>3} {'R':>6} {'Y':>9} {'C':>9} {'V':>9} {'Bh':>9} "
          f"{'Hh':>9} {'hidden':>11} {'iters':>5}")
    for r in shk:
        if r.t in (0, 9, 10, 11, 20, 30, p.T):
            print(f"{r.t:3d} {r.R:6.3f} {r.Y:9.4f} {r.C:9.4f} {r.V:9.4f} "
                  f"{r.Bh:9.4f} {r.Hh:9.4f} {r.hidden_residual:11.2e} "
                  f"{r.iterations:5d}")

    print("\nKey results")
    print(f"  Steady state: Y* = {ss['Y']:.4f}, YD* = {ss['YD']:.4f}, "
          f"C* = {ss['C']:.4f}, V* = {ss['V']:.4f}, Bh* = {ss['Bh']:.4f}, "
          f"H* = {ss['Hh']:.4f}")
    print(f"  Shock: dY on impact = {shk[10].Y - base[10].Y:.4f}; "
          f"dY at t={p.T} = {shk[p.T].Y - base[p.T].Y:.4f}")
    # Benchmark against Godley-Lavoie (2012) PC stationary values
    assert abs(ss["Y"] - 106.4865) < 1e-3, "steady-state Y benchmark mismatch"
    assert abs(ss["YD"] - 86.4865) < 1e-3, "steady-state YD benchmark mismatch"
    assert abs(ss["Bh"] - 64.8649) < 1e-3, "steady-state Bh benchmark mismatch"
    assert abs(ss["Hh"] - 21.6216) < 1e-3, "steady-state H benchmark mismatch"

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
        assert c["max_portfolio"] < 1e-9, "portfolio adding-up/bounds fail"

    print("\nAll SFC validation checks passed.")


if __name__ == "__main__":
    main()
