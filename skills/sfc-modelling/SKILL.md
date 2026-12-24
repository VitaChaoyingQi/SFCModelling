---
name: sfc-modelling
description: Use when building, extending, simulating, or reviewing a Stock-Flow Consistent (SFC) macroeconomic model, including transaction-flow and balance-sheet matrices, sectoral budget constraints, redundant/hidden equations, Godley-Lavoie-style models, flow-of-funds data, calibration, and fiscal or monetary scenario simulations.
---

# SFC Modelling

## Overview

A Stock-Flow Consistent model is an accounting system first and a behavioural model second. Every flow has a counterparty, every financial asset is someone's liability, every stock moves only through flows and revaluations, and the complete equation system contains a redundant equation that must be checked rather than solved.

Core rule: **matrices → identities → behaviour → constrained solution → validation in every period.** If consistency is only asserted in prose, the model is not finished.

## Quick Reference

| Stage | Required output | Gate before moving on |
|---|---|---|
| 1. Frame | Research question, sectors, assets, timing, horizon | Scope is no larger than the question needs |
| 2. Account | Balance-sheet matrix (BSM) and transaction-flow matrix (TFM) | Financial rows and sector columns balance; signs are fixed |
| 3. Close | Identities, redundant equation, behavioural equations | Independent equations = endogenous variables |
| 4. Calibrate | Parameters, initial stocks, baseline steady state | Baseline is stationary or has a documented trend |
| 5. Solve | Period-by-period solver with residuals stored | Solver converges and all equation residuals are small |
| 6. Validate | Reconstructed matrices, hidden-equation residual | Every check passes in every period and scenario |

## Workflow

Copy this checklist and complete it in order:

- [ ] 1. Frame the model
- [ ] 2. Build the BSM, TFM, and revaluation matrix before writing behaviour
- [ ] 3. Derive identities, isolate the redundant equation, and count equations
- [ ] 4. Specify behavioural equations, closure, and timing
- [ ] 5. Set initial stocks and a consistent baseline
- [ ] 6. Solve period by period
- [ ] 7. Run baseline and shock scenarios
- [ ] 8. Pass the validation gate

### 1. Frame the model

Write down, in one short block:

- The research question and the smallest sector/asset structure that can answer it.
- Sectors and their consolidation (for example households, non-financial firms, banks, government, central bank, rest of the world).
- Real assets, financial assets, and liabilities; whether the economy is open or closed.
- Price convention: fixed prices, flexible prices, or explicit valuation of assets.
- Time convention: period length, `t = 0` initial state, whether stocks are beginning- or end-of-period, and the simulation horizon.
- A variable glossary with units and timing. Mark predetermined variables (lags), endogenous variables, exogenous variables, and parameters.

### 2. Build the accounting matrices first

Use one consistent sign convention per table and state it above each table. The BSM and TFM conventions below deliberately differ for financial stocks and flows.

**Balance-sheet matrix (BSM)**

- Rows: assets and liabilities (money, deposits, loans, bonds, equities, capital, and so on).
- Columns: sectors.
- Enter assets as `+` and liabilities as `−`.
- Every financial asset row must sum to zero: the asset held by one sector is the liability of another.
- Each sector's net worth is the sum of its column. Put net worth in a clearly labelled memo row; the sum of net worth across sectors equals the value of real assets in a closed economy.
- Real assets (capital, inventories) do not have a matching financial liability; their row sums are positive and are balanced in aggregate by net worth.

**Transaction-flow matrix (TFM)**

- Rows: transactions, grouped into current account (consumption, government spending, wages, taxes, interest, transfers, investment) and capital/financial account (changes in money, loans, bonds, equities, and so on).
- Columns: sectors. Add memo columns only if clearly excluded from the balance condition.
- Use a convention in which each column sums to zero. One standard choice: current receipts are `+`, current payments are `−`; net acquisition of a financial asset is `−` (a use of saving), and net incurrence of a financial liability is `+` (a source of funds). The BSM uses the opposite sign convention for stocks (assets `+`, liabilities `−`), so state each table's signs explicitly.
- Every row must sum to zero: each transaction has a payer and a receiver, or an asset increase and a liability increase.
- Every sector column must sum to zero: `current receipts − current payments − net acquisition of financial assets + net incurrence of liabilities = 0`. Equivalently, net lending equals net acquisition of financial assets minus net incurrence of liabilities.
- Keep memo items (GDP, net lending, depreciation if non-cash) outside the rows that must sum to zero.

**Revaluation matrix**

- Rows: assets; columns: sectors.
- Record holding gains and losses from price or exchange-rate changes separately from transactions.
- For financial assets, each row sums to zero across sectors: one sector's holding gain is another sector's loss.
- Stock-flow law for every asset/liability of every sector:

```text
S_t = S_{t-1} + flows_t + revaluation_t
```

Do not fold capital gains into a transaction row to make a matrix balance.

### 3. Derive identities, isolate the redundant equation, and count equations

1. Read the accounting identities directly from the matrices: one budget identity per sector column, one stock-flow equation per stock, and the zero-sum condition for every transaction row.
2. Identify the **redundant (hidden) equation**. It is the identity logically implied by the others through Walras's law, usually one sector's budget constraint or one asset-market clearing condition. In a model with several independent accounting blocks there can be more than one; document each.
3. Remove the redundant equation from the set of equations the solver must satisfy. Keep it in the validation suite and evaluate its residual in every period.
4. Classify every variable per period as endogenous, predetermined (lagged), exogenous, or parameter. Count:
   - number of endogenous variables to be solved in a period;
   - number of independent equations (identities plus behavioural equations, excluding the redundant equation).
   The two counts must be equal. If they are not, find the missing or double-counted equation; do not silently drop a behavioural equation.
5. Do not use the redundant equation to pin down a variable while also using all the equations that imply it. That over-determines the system or makes the Jacobian singular.

State the hidden equation explicitly, for example: `redundant: H_h = H_s` (household money holdings equal government money supply).

### 4. Specify behaviour, closure, and timing

- Every endogenous variable not already determined by an accounting identity needs exactly one behavioural or institutional equation: consumption, investment, portfolio allocation, price setting, expectations, tax and spending rules, bank lending, or a market-clearing condition.
- Portfolio equations must satisfy the adding-up constraint: shares sum to one and the implied asset demand for the omitted asset is the residual.
- Keep behaviour separate from accounting. `C = Y − T` is an identity only if saving is defined as the residual; it is not a consumption function.
- Make timing explicit. End-of-period stocks are `S_t`; opening stocks are `S_{t-1}`. Consumption, investment, and interest payments typically depend on lagged stocks, and interest is usually paid on the opening stock at a stated rate and timing. Do not place an end-of-period stock on the right-hand side of a current-period behavioural equation unless it is part of a simultaneous block you intend to solve.
- Write the initial period's identities separately if `t = 0` is a stationary state or is calibrated from data.
- Record for every parameter whether it is estimated, calibrated, or imposed, and cite the source. For empirical SFC work, reconcile sector and instrument classifications in national accounts and flow-of-funds data, document reclassifications and gaps, and never invent a counterpart entry just to force balance.

### 5. Set initial stocks and a consistent baseline

- Choose initial stocks that satisfy the BSM at `t = 0`: financial rows sum to zero, sector net worth is consistent, and the aggregate net worth equals real assets in a closed economy.
- Set lagged values consistently with those stocks and with the initial flow configuration.
- Derive or numerically solve the steady state, or clearly state that the baseline is a transition path rather than a stationary state.
- Run the baseline first. In a stationary model, the baseline should not drift; in a growth model, the documented ratios should be stable.

### 6. Solve period by period

- Separate recursive equations from simultaneous blocks. Solve recursive equations in dependency order.
- For a simultaneous block, use Gauss-Seidel/fixed-point iteration when the block is a contraction, or Newton/Broyden/root-finding when it is not. The presence of a linear-looking goods-market equation does not guarantee that the whole block can be solved one equation at a time.
- Set a convergence tolerance and maximum iteration count. Store the number of iterations and the maximum residual per period; failure to converge is a model result to diagnose, not something to hide with a larger iteration cap.
- Solve only the independent equations. Evaluate the redundant equation after the period is solved.
- Use absolute tolerances for stationary models and relative tolerances for growing models, where the scale of the variables rises over time.

### 7. Run baseline and shock scenarios

- Define the shock path precisely: variable, size, start period, duration, temporary or permanent, anticipated or unanticipated.
- Run the baseline and the shocked scenario with the same solver, tolerance, and initial conditions.
- Report both levels and deviations (or ratios in a growth model), the impact and peak responses, and persistence. For a fiscal shock, state the multiplier definition and horizon.
- Check that the shock's financing is in the TFM and BSM. A spending increase without a matching tax, bond, or money-flow adjustment is not a closed model.
- Run at least one sensitivity check: solver tolerance, an alternative solver, or a key parameter. Note any constraint failures such as negative loans, negative capital, or portfolio shares outside `[0, 1]`.

### 8. Validation gate

Do not claim the model is stock-flow consistent until all of these pass and are reported with numbers:

- [ ] **BSM:** every financial asset row sums to zero; every sector column reconciles to net worth; initial stocks satisfy the same conditions.
- [ ] **TFM:** every transaction row and every sector column sums to zero, reconstructed from the simulated flows in every period and scenario.
- [ ] **Stock-flow law:** `S_t − S_{t-1} = flows_t + revaluation_t` for every stock, every sector, every period.
- [ ] **Redundant equation:** its residual is below the chosen tolerance in every period, in the baseline and every shock. Report the maximum absolute or relative residual. A residual that fails only during a shock is still a failure.
- [ ] **Equation system:** all independent equations hold numerically at the solution; solver converged in every period; equation count equals endogenous variable count.
- [ ] **Initial conditions:** BSM holds at `t = 0`; baseline is stationary or has documented stable ratios.
- [ ] **Behavioural restrictions:** adding-up constraints, non-negativity where required, and parameter bounds hold; parameters and data sources are documented.
- [ ] **Reproducibility:** a script regenerates the baseline, shock, matrices, and residual checks from a clean state.

If a check fails, do not adjust the reported results by hand. Find whether the cause is an omitted counterparty, a missing flow row, a timing error, an inconsistent initial stock, or solver non-convergence, and fix the model.

## Common Mistakes

| Mistake | Why it fails | Fix |
|---|---|---|
| Writing behavioural equations and code before matrices | Accounting gaps become hidden in residuals | Build BSM and TFM first; derive identities from them |
| Solving every accounting identity including the redundant one | System is over-determined or singular | Isolate the hidden equation; exclude it from the solver and test it |
| Checking matrix sums only on paper or only at `t = 0` | Simulation can still violate accounting later | Reconstruct BSM and TFM from simulated flows every period |
| Using end-of-period stocks on the right-hand side of current behaviour | Implicit timing and spurious dynamics | Use beginning-of-period lags or solve the simultaneous block explicitly |
| Treating revaluation as a transaction | Double-counts flows and breaks zero-sum rows | Keep a separate revaluation matrix and use the stock-flow law |
| Choosing arbitrary initial stocks | Initial balance sheet does not close | Derive stocks from the BSM and initial steady state |
| Calling the hidden-equation residual "verified" without reporting it | Consistency is asserted, not demonstrated | Report max residual per scenario and period; fail loudly above tolerance |
| Filling empirical gaps with a plug that has no counterparty | Accounting identity hides a data error | Document the gap and use an explicit, balanced estimate |
| Changing solver tolerance to make a residual disappear | Convergence problem is masked | Diagnose the equation block, scaling, or initial guess |
| Adding sectors or assets without updating the equation count | Model becomes under- or over-determined | Rebuild matrices, recount equations and endogenous variables, re-identify hidden equations |

## Worked Example

See [references/worked-example-sim.md](references/worked-example-sim.md) for a complete Godley–Lavoie SIM model with BSM, TFM, equations, steady state, temporary fiscal shock, and validation. The runnable implementation is [references/sim_model.py](references/sim_model.py):

```bash
python references/sim_model.py
```

It uses only the Python standard library and prints the baseline, shock path, and residuals.

## Reviewing an Existing SFC Model

When asked to audit or debug a model rather than build one:

1. Reconstruct its BSM, TFM, and revaluation matrix from the documentation or code; if it has none, say so as a finding.
2. Check sign conventions, row/column balance, stock-flow timing, and whether a redundant equation is named and excluded from the solver.
3. Count independent equations against endogenous variables.
4. Run the code and rebuild the matrices and hidden-equation residual from the output for every period and scenario.
5. Report findings in severity order: accounting failure, equation-count or closure failure, timing error, calibration/data issue, presentation issue. Give the exact correction and the check that would catch it.
