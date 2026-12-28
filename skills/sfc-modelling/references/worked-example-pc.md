# Worked Example: Godley–Lavoie PC Model

## Contents

- Scope and timing
- Balance-sheet matrix
- Transaction-flow matrix
- Equations and equation count
- Steady state and interest-rate shock
- Solver and validation
- Running the code
- Limitations

This is the portfolio-choice model from Godley and Lavoie, *Monetary Economics* 2e (2012), Chapter 4 (Model PC). It adds government bills and a central bank to the SIM model, introduces a portfolio decision between money and bills, and makes interest payments depend on lagged bills. The runnable implementation is `references/pc_model.py`.

## Scope and timing

- Period `t` is one year; stocks are end-of-period. `X[-1]` is the value at the end of period `t - 1`.
- Sectors: households, firms (production), government, central bank. Firms produce to demand and have zero net worth.
- Assets/liabilities: money `H` (household asset, central-bank liability) and government bills `B` (household and central-bank asset, government liability). Fixed prices, wage rate `W = 1`.
- `t = 0` is an analytical steady state with `R = 0.025`, `G = 20`, `θ = 0.2`, `α1 = 0.6`, `α2 = 0.4`, `λ0 = 0.635`, `λ1 = 5`, `λ2 = 0.01`.
- Interest is paid on opening bills: households receive `R[-1]·Bh[-1]`; the government pays interest to households and the central bank; central-bank profits are remitted to the government.
- The hidden equation is `Hh = Hs` (households' money equals central-bank money supply). It is checked after each period, not imposed as a solved equation.

## Balance-sheet matrix

Signs: asset `+`, liability `−`. Financial rows sum to zero.

| Item | Households | Firms | Government | Central bank | Total |
|---|---:|---:|---:|---:|---:|
| Money `H` | `+Hh` | 0 | 0 | `−Hs` | 0 |
| Bills `B` | `+Bh` | 0 | `−Bs` | `+Bcb` | 0 |
| Net worth (memo = column sum) | `+V` | 0 | `−Bs` | `Bcb − Hs = 0` | 0 |

At the steady state: `Hh = Hs = 21.6216`, `Bh = 64.8649`, `Bcb = 21.6216`, `Bs = 86.4865`, `V = 86.4865`. The household column gives `V = Bh + Hh`.

## Transaction-flow matrix

Signs follow the skill's standard convention: current receipts `+`, current payments `−`; net acquisition of a financial asset `−` (use of saving), net incurrence of a financial liability `+` (source of funds). Every row and column sums to zero.

| Transaction | Households | Firms | Government | Central bank | Total |
|---|---:|---:|---:|---:|---:|
| Consumption `C` | `−C` | `+C` | 0 | 0 | 0 |
| Government spending `G` | 0 | `+G` | `−G` | 0 | 0 |
| Wages `Y` | `+Y` | `−Y` | 0 | 0 | 0 |
| Taxes `T` | `−T` | 0 | `+T` | 0 | 0 |
| Interest on bills (households) | `+R[-1]·Bh[-1]` | 0 | `−R[-1]·Bh[-1]` | 0 | 0 |
| Interest on bills (central bank) | 0 | 0 | `−R[-1]·Bcb[-1]` | `+R[-1]·Bcb[-1]` | 0 |
| Central-bank profits to government | 0 | 0 | `+R[-1]·Bcb[-1]` | `−R[-1]·Bcb[-1]` | 0 |
| Change in money `ΔH` | `−ΔHh` | 0 | 0 | `+ΔHs` | 0 |
| Change in bills `ΔB` | `−ΔBh` | 0 | `+ΔBs` | `−ΔBcb` | 0 |
| **Column total** | **0** | **0** | **0** | **0** | **0** |

The household column gives `Y − T + R[-1]·Bh[-1] − C − ΔHh − ΔBh = 0`, i.e. `YD − C = ΔV`. The firm column gives `C + G − Y = 0`. The government column gives `−G + T − R[-1]·Bh[-1] + ΔBs = 0`, the government budget identity. The central-bank column gives `−ΔBcb + ΔHs = 0`.

## Equations and equation count

Exogenous and parameters: `G`, `R = Rbar`, `α1`, `α2`, `λ0`, `λ1`, `λ2`, `θ`; predetermined stocks `V[-1]`, `Bh[-1]`, `Bs[-1]`, `Bcb[-1]`, `Hs[-1]`.

Independent equations (11):

1. `Y = C + G` (4.1)
2. `YD = Y − T + R[-1]·Bh[-1]` (4.2)
3. `T = θ·(Y + R[-1]·Bh[-1])` (4.3)
4. `V = V[-1] + (YD − C)` (4.4)
5. `C = α1·YD + α2·V[-1]` (4.5)
6. `Hh = V − Bh` (4.6)
7. `Bh = V·λ0 + V·λ1·R − λ2·YD` (4.7)
8. `Bs − Bs[-1] = (G + R[-1]·Bs[-1]) − (T + R[-1]·Bcb[-1])` (4.8)
9. `Hs − Hs[-1] = Bcb − Bcb[-1]` (4.9)
10. `Bcb = Bs − Bh` (4.10)
11. `R = Rbar` (4.11)

Endogenous variables per period (11): `Bcb`, `Bh`, `Bs`, `C`, `Hh`, `Hs`, `R`, `T`, `V`, `Y`, `YD`. With `G` exogenous and lagged stocks predetermined, the count matches.

**Redundant equation:**

```text
Hh = Hs
```

It follows from the household, government, and central-bank budget identities and the bill market clearing condition; the central-bank balance sheet `Bcb = Hs` is implied as well. It is excluded from the 11 independent equations and checked after each period. If it were included as a 12th equation, the system would be over-determined.

## Steady state and interest-rate shock

In the stationary state, `C = YD`, `ΔV = ΔBh = ΔHh = 0`, `T = θ·(Y + R·Bh)`, and `G = T − R·Bh`. From the consumption function:

```text
V = (1 − α1)·YD / α2
Bh = V·(λ0 + λ1·R) − λ2·YD
T = θ/(1 − θ)·YD
G = T − R·Bh
```

With the baseline parameters:

```text
YD* = C* = 86.4865
Y*        = 106.4865
T*        = 21.6216
V*        = 86.4865
Bh*       = 64.8649
Hh* = Hs* = 21.6216
Bs*       = 86.4865
Bcb*      = 21.6216
```

The shock raises the policy interest rate permanently:

```text
R_t = 0.035  for t ≥ 10
R_t = 0.025  otherwise
```

On impact, `dY = 0.5988`; by `t = 60`, `dY = 3.6017`. Higher interest income raises household disposable income and wealth, and the portfolio shifts toward bills; the model adjusts gradually because consumption depends on lagged wealth and interest is paid on lagged bills.

## Solver and validation

For each period, given lagged stocks, the simultaneous block reduces to a fixed point in `Y`:

```text
T = θ·(Y + R·Bh[-1])
YD = Y − T + R·Bh[-1]
C = α1·YD + α2·V[-1]
Y_new = C + G
```

Iterate to tolerance `1e-12`, then compute the remaining variables and stocks. Because the block is linear and a contraction at these parameters, the fixed point converges in about 30–40 iterations per period after the shock. The code stores the iteration count.

After each period the checks are:

- `Hh − Hs` (hidden equation residual) below tolerance;
- `Bh + Bcb − Bs = 0`, `Hh − Hs = 0`, `V = Bh + Hh`, `Bcb = Hs` (BSM);
- every TFM row and sector column sums to zero when rebuilt from simulated flows;
- stock-flow law for `V`, `Bh`, `Bcb`, `Hh`, `Hs`;
- portfolio adding-up: `(Bh + Hh)/V = 1` and shares non-negative.

The runnable file prints the analytical steady state, selected periods, key results, and all maximum residuals. The PC steady state values are asserted against the published benchmark (`Y ≈ 106.4865`, `YD ≈ 86.4865`, `Bh ≈ 64.8649`, `Hh ≈ 21.6216`). The hidden residual accumulates from round-off over the horizon (about `1.7e-11` at `t = 60`), so choose the validation tolerance with the horizon and solver tolerance in mind.

## Running the code

From the skill directory:

```bash
python references/pc_model.py
```

The code uses only the Python 3 standard library and exits non-zero if any validation check fails. To extend the model (for example to long-term bonds and capital gains as in Model LP, or bank loans and production as in DIS), add the new BSM and TFM rows first, then redo the equation count and re-identify the hidden equation.

## Limitations

PC is still a fixed-price model without production, inventories, capital accumulation, long-term bond prices, bank lending, or an open-economy sector. It demonstrates multiple assets, a central bank, portfolio adding-up, and interest timing; it is not a realistic policy model.
