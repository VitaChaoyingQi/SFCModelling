# Worked Example: Godley–Lavoie SIM Model

## Contents

- Scope and timing
- Balance-sheet matrix
- Transaction-flow matrix
- Equations and equation count
- Steady state and fiscal shock
- Solver and validation
- Running the code

This is the simplest complete Stock-Flow Consistent model from Godley and Lavoie, *Monetary Economics* (2007), Chapter 3. It has households, firms, and a government, one financial asset (money), fixed prices, and a temporary government-spending shock.

## Scope and timing

- Period `t` is one year; stocks are end-of-period. `X[-1]` means `X` at the end of period `t - 1`.
- `t = 0` is the initial stationary state with money stock `H_0 = 80`.
- Wage rate `W = 1`; government spending `G_d` is exogenous; output adjusts to demand.
- Firms produce to demand and distribute all income; their net worth and financial stocks are zero.

## Balance-sheet matrix

Signs: asset `+`, liability `−`. Financial rows sum to zero. Net worth is the sum of each sector's column; the memo row is not added a second time.

| Item | Households | Government | Total |
|---|---:|---:|---:|
| Money `H` | `+H` | `−H` | 0 |
| Net worth (memo = column sum) | `+H` | `−H` | 0 |

At `t = 0`, `H = 80`: households hold 80 of money, the government has a liability of 80, and aggregate net worth is zero because this model has no real capital.

## Transaction-flow matrix

Signs follow the skill's standard TFM convention: current receipts `+`, current payments `−`; net acquisition of a financial asset `−` (use of saving), net incurrence of a financial liability `+` (source of funds). Every row and column sums to zero. Note that the BSM uses assets `+`, liabilities `−` for stocks.

| Transaction | Households | Firms | Government | Total |
|---|---:|---:|---:|---:|
| Consumption `C` | `−C` | `+C` | 0 | 0 |
| Government spending `G` | 0 | `+G` | `−G` | 0 |
| Wages `W·N` | `+W·N` | `−W·N` | 0 | 0 |
| Taxes `T` | `−T` | 0 | `+T` | 0 |
| Change in money `ΔH` | `−ΔH_h` | 0 | `+ΔH_s` | 0 |
| **Column total** | **0** | **0** | **0** | **0** |

The household column gives `−C + W·N − T − ΔH_h = 0`, which is the household budget identity. The firm column gives `C + G − W·N = 0`, and the government column gives `−G + T + ΔH_s = 0`.

## Equations and equation count

Exogenous and parameters: `G`, `W = 1`, `α1 = 0.6`, `α2 = 0.4`, `θ = 0.2`, and lagged stocks `H_h[-1]`, `H_s[-1]`.

Independent equations (11):

1. `C_s = C_d` — consumption goods supplied equals demanded.
2. `G_s = G_d` — government spending is exogenous.
3. `T_s = T_d` — taxes paid equals taxes due.
4. `N_s = N_d` — labour supplied equals demanded.
5. `Y_D = W·N_s − T_s` — disposable income.
6. `T_d = θ·W·N_s` — tax function.
7. `C_d = α1·Y_D + α2·H_h[-1]` — consumption function.
8. `H_h = H_h[-1] + Y_D − C_d` — household money accumulation.
9. `H_s = H_s[-1] + G_d − T_d` — government money issuance.
10. `Y = C_s + G_s` — output equals demand.
11. `N_d = Y / W` — labour demand.

Endogenous variables per period (11): `C_s`, `C_d`, `G_s`, `T_s`, `T_d`, `N_s`, `N_d`, `Y_D`, `H_h`, `H_s`, `Y`. With `G_d` exogenous and `H_h[-1]`, `H_s[-1]` predetermined, the count matches.

**Redundant equation:**

```text
H_h = H_s
```

It follows from the household and government budget identities and the zero-sum money row. It is excluded from the 11 independent equations and checked after each period. If it were included, the system would have 12 equations for 11 unknowns.

## Steady state and fiscal shock

In the stationary state, `ΔH = 0`, so `G = T = θY`. Hence:

```text
Y* = G / θ = 20 / 0.2 = 100
T* = 20
Y_D* = 80
C* = 80
H_h* = H_s* = 80
```

This satisfies the consumption function: `0.6(80) + 0.4(80) = 80`.

The shock raises government spending temporarily:

```text
G_t = 25  for t = 10, ..., 14
G_t = 20  otherwise
```

Because the model starts at `H_0 = 80`, the baseline is flat. The shock raises output on impact and, after spending returns to 20, the extra money stock keeps output above baseline for many periods while taxes gradually drain it back to the original steady state.

## Solver and validation

For each period, solve the goods-market equation by fixed-point iteration:

```text
Y_new = α1·(1 − θ)·Y + α2·H_h[-1] + G
```

Iterate to tolerance `1e-12`, then compute all flows and stocks. In a linear model this reduces to the closed-form solution `Y = [α2·H_h[-1] + G] / [1 − α1(1 − θ)]`, but the iteration makes the simultaneous-block solving step explicit. The worked example code uses the iteration.

After each period the checks are:

- `H_h − H_s` (hidden equation residual) below tolerance.
- Both money accumulation identities hold: `ΔH_h = Y_D − C` and `ΔH_s = G − T`.
- Every TFM row and sector column sums to zero when rebuilt from simulated flows.
- The BSM holds: money row sums to zero and net worth equals the column sums.

The runnable file `references/sim_model.py` produces a table and prints all maximum residuals. Expected baseline values are `Y = 100`, `C = 80`, `T = 20`, `H_h = H_s = 80`; the maximum hidden-equation residual should be at machine-precision scale.

## Running the code

From the skill directory:

```bash
python references/sim_model.py
```

The code requires only the Python 3 standard library. To extend the model (for example, add government bonds, a banking sector, or a second asset), add the new BSM and TFM rows first, then redo the equation count and re-identify the redundant equation.

## Limitations

SIM is deliberately minimal: no interest rates, no portfolio choice, no capital accumulation, no banking sector, and no open-economy sector. It demonstrates the accounting-first workflow, not a realistic policy model.
