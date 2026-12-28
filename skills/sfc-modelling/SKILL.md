---
name: sfc-modelling
description: Use when building, extending, simulating, or reviewing a Stock-Flow Consistent (SFC) macroeconomic model, including transaction-flow and balance-sheet matrices, sectoral budget constraints, redundant/hidden equations, Godley-Lavoie-style models, flow-of-funds data, calibration, and fiscal or monetary scenario simulations.
version: 2.0
updated: 2026-12-28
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

## Model Ladder and References

Build up from the smallest model that answers the question. Each rung adds one accounting block; redo the BSM, TFM, equation count, and hidden-equation check after every extension. See [references/model-ladder.md](references/model-ladder.md) for the full Godley–Lavoie model catalogue covered by the reference repositories, and [references/source-notes.md](references/source-notes.md) for what this skill borrows from each framework.

| Rung | Model (G&L ch.) | What it adds | Runnable / reference |
|---|---|---|---|
| 1 | SIM (ch. 3) | Money, government, fixed prices, demand-determined output | [references/sim_model.py](references/sim_model.py) |
| 2 | SIMEX (ch. 3) | Expected disposable income as a behavioural variable | kennt `Chapter 3 Model SIMEX.ipynb`; brianr747 `gl_book` SIMEX1 |
| 3 | PC (ch. 4) | Government bills and central bank, portfolio choice, interest on lagged bills | [references/pc_model.py](references/pc_model.py) |
| 4 | LP (ch. 5) | Long-term bonds, bond prices, capital gains, expected returns | kennt `Chapter 5 Model LP.ipynb` |
| 5 | DIS (ch. 9) | Production, inventories, bank loans and deposits, mark-up pricing | kennt `Chapter 9 Model DIS.ipynb` |
| 6 | BMW (ch. 7) | Capital stock, investment, bank loans and deposits | kennt `Chapter 7 Model BMW.ipynb` |
| 7 | OPEN (ch. 6) | Two countries, exchange rate, exports/imports, gold reserves | kennt `Chapter 6 Model OPEN.ipynb`; brianr747 external-sector examples |
| 8 | GROWTH (ch. 11) | Growth, inflation, equity, multiple assets, commercial banks | kennt `Chapter 11 Model GROWTH.ipynb` |
| 9 | OPENFLEX (ch. 12) | Flexible exchange rate; needs a Newton/Broyden-type solver | kennt `Chapter 12 Model OPENFLEX.ipynb` |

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

**Encoding the equation system (before coding the solver):**

- Keep a machine-readable equation list with one equation per endogenous variable. Tag every variable with a description, units, and role (endogenous, predetermined, exogenous, parameter); tag every equation with its source (textbook equation number, assumption, or data note). This is how a reader maps code back to the model.
- Standardise notation: `X(-1)` for a one-period lag, `ΔX = X − X(-1)` for a stock change, and explicit expectation names (`YD_e`, `VE`, `Ske`). Do not let two names denote the same concept or let one name switch between level and flow.
- Reduce the system before solving: substitute exact definitional equalities (`A = B` where one variable is only an alias), drop decorative variables that no other equation uses, and detect equality loops (`A = B` and `B = A`) as errors. Frameworks such as brianr747/SFC_models do this mechanically; hand-built models should do it at least in review.
- If equations are generated from sector/cash-flow objects, audit the generated list: every registered cash flow must appear once in each counterparty column, and the classification of a flow as income, transfer, or financing must be explicit.
- Write out the equation count explicitly: endogenous variables per period versus independent equations (identities plus behavioural equations, excluding the redundant equation). State which variables are predetermined, exogenous, or parameters, and state whether the count changes after adding expectations or auxiliary definitions.

### 4. Specify behaviour, closure, and timing

- Every endogenous variable not already determined by an accounting identity needs exactly one behavioural or institutional equation: consumption, investment, portfolio allocation, price setting, expectations, tax and spending rules, bank lending, or a market-clearing condition.
- Portfolio equations must satisfy the adding-up constraint: shares sum to one and the implied asset demand for the omitted asset is the residual.
- Keep behaviour separate from accounting. `C = Y − T` is an identity only if saving is defined as the residual; it is not a consumption function.
- Make timing explicit. End-of-period stocks are `S_t`; opening stocks are `S_{t-1}`. Consumption, investment, and interest payments typically depend on lagged stocks, and interest is usually paid on the opening stock at a stated rate and timing. Do not place an end-of-period stock on the right-hand side of a current-period behavioural equation unless it is part of a simultaneous block you intend to solve.
- Write the initial period's identities separately if `t = 0` is a stationary state or is calibrated from data.
- If expected variables enter behaviour, specify the expectation rule as a behavioural equation and add it to the equation count (for example SIMEX `YD_e = YD[-1]`, PC expected wealth/income, or adaptive expectations `X_e = β·X[-1] + (1−β)·X_e[-1]`). State whether expectations use only lagged information or form a simultaneous block, and check whether the steady state is unchanged.
- Interest payments and debt service use the opening (lagged) stock and the stated rate convention. Public-sector interest paid to the central bank and any remittance of central-bank profits must appear in both sectors' budgets and in the TFM.
- Record for every parameter whether it is estimated, calibrated, or imposed, and cite the source. For empirical SFC work, reconcile sector and instrument classifications in national accounts and flow-of-funds data, document reclassifications and gaps, and never invent a counterpart entry just to force balance.

### 5. Set initial stocks and a consistent baseline

- Choose initial stocks that satisfy the BSM at `t = 0`: financial rows sum to zero, sector net worth is consistent, and the aggregate net worth equals real assets in a closed economy.
- Set lagged values consistently with those stocks and with the initial flow configuration.
- Derive or numerically solve the steady state, or clearly state that the baseline is a transition path rather than a stationary state.
- Choose and document one starting convention. Two standard ones are: (a) start directly at an analytical steady state (used by `references/sim_model.py` and `references/pc_model.py`); (b) start from simple or zero initial stocks and repeatedly solve the model until the solution settles, then treat the converged path as the baseline (used in the kennt notebooks, and in Godley–Lavoie tables that begin from scratch). Do not compare benchmark values generated under one convention with a run using the other.
- Compute analytical steady state values or initial guesses where possible and pass them as starting values; this is standard practice for larger models (for example in DIS: `UC = W/PR`, `NHUC = (1 + sigmat·Rlbar)·UC`, `P = (1 + phi)·NHUC`, `YDkhs = alpha0/(1 − alpha1 − alpha2·sigmat·UC/P)`). Record initial values entered as expressions separately from numerical values, and respect evaluation order.
- If the steady state is found numerically, state the convergence criterion and grid: repeated solves, maximum outer iterations, tolerance on successive solutions, and the resulting maximum change. A residual above tolerance means the baseline is not yet stationary.
- Run the baseline first. In a stationary model, the baseline should not drift; in a growth model, the documented ratios should be stable.

### 6. Solve period by period

- Separate recursive equations from simultaneous blocks. Solve recursive equations in dependency order. Reduce exact-match definitional equalities and decorative variables first; this shrinks the simultaneous block and exposes loops.
- For a simultaneous block, use Gauss-Seidel/fixed-point iteration when the block is a contraction, or Newton/Broyden/root-finding when it is not. The presence of a linear-looking goods-market equation does not guarantee that the whole block can be solved one equation at a time. Flexible-price or flexible-exchange-rate models often require a Jacobian-based method (the kennt OPENFLEX notebook switches to Broyden); do not keep a fixed-point solver that fails to converge.
- Distinguish two failure modes in the solver and report which one occurred: failure to converge within tolerance/iterations (a numerical or block-structure problem) and no equilibrium existing (a behavioural or parameter problem). Treat both as diagnostics to investigate, not as reasons to loosen tolerance silently.
- Treat the initial steady-state solve as a separate phase from the simulation: verify that lagged values are updated consistently after period 0 and that the baseline starts stationary (or on its documented balanced-growth path).
- Set a convergence tolerance and maximum iteration count. Store the number of iterations and the maximum residual per period; failure to converge is a model result to diagnose, not something to hide with a larger iteration cap.
- Solve only the independent equations. Evaluate the redundant equation after the period is solved.
- Use absolute tolerances for stationary models and relative tolerances for growing models, where the scale of the variables rises over time. Where a multiplicative model has an analytical reduced form, use it to cross-check a numerical solver before trusting the numerical path.

### 7. Run baseline and shock scenarios

- Define the shock path precisely: variable, size, start period, duration, temporary or permanent, anticipated or unanticipated. Typical families: fiscal spending (`G`), tax rate (`θ`), policy interest rate (`Rbar`), mark-up (`φ`), target inventory ratio (`sigmat`), autonomous consumption (`alpha0`), expected income (`YDstar`), or a temporary change in a behavioural parameter (`alpha1`, `omega0`, export propensity `eps0`).
- Run the baseline and the shocked scenario with the same solver, tolerance, and initial conditions. For stochastic shocks (for example random errors in expectations), fix the random seed, state the seed and distribution, and use the same draws across the baseline and shocked paths where relevant.
- Report both levels and deviations (or ratios in a growth model), the impact and peak responses, and persistence. For a fiscal shock, state the multiplier definition and horizon. In a growth model, compare ratios and proportional deviations from baseline; level differences grow mechanically.
- Check that the shock's financing is in the TFM and BSM. A spending increase without a matching tax, bond, or money-flow adjustment is not a closed model. A permanent interest-rate shock changes interest income and the government deficit; both must show up in the flow matrices.
- Run at least one sensitivity check: solver tolerance, an alternative solver method, a different initial guess, a random seed, or a key parameter. Note any constraint failures such as negative loans, negative capital, or portfolio shares outside `[0, 1]`.

### 8. Validation gate

Do not claim the model is stock-flow consistent until all of these pass and are reported with numbers:

- [ ] **BSM:** every financial asset row sums to zero; every sector column reconciles to net worth; initial stocks satisfy the same conditions.
- [ ] **TFM:** every transaction row and every sector column sums to zero, reconstructed from the simulated flows in every period and scenario.
- [ ] **Stock-flow law:** `S_t − S_{t-1} = flows_t + revaluation_t` for every stock, every sector, every period.
- [ ] **Redundant equation:** its residual is below the chosen tolerance in every period, in the baseline and every shock. Report the maximum absolute or relative residual. A residual that fails only during a shock is still a failure.
- [ ] **Equation system:** all independent equations hold numerically at the solution; solver converged in every period; equation count equals endogenous variable count.
- [ ] **Initial conditions:** BSM holds at `t = 0`; baseline is stationary or has documented stable ratios.
- [ ] **Behavioural restrictions:** adding-up constraints, non-negativity where required, and parameter bounds hold; parameters and data sources are documented. For portfolio models, shares sum to one and the residual asset demand is non-negative.
- [ ] **Benchmark cross-check:** for a textbook model, compare baseline and impact values with the published table or a trusted reference implementation; state the source and tolerance. For a model built from sector/cash-flow objects, compare the generated equation list and baseline against an independent implementation or analytical steady state.
- [ ] **Solver accounting:** the method used, iterations per period, tolerance, and maximum residual are reported; a failed or non-convergent run is reported as a failure.
- [ ] **Reproducibility:** a script regenerates the baseline, shock, matrices, and residual checks from a clean state; random seeds and solver settings are recorded.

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
| Comparing a run started at steady state with a book table generated from zero initial stocks | Initialization convention changes the path and benchmark values | Match the starting convention to the benchmark; state which one is used |
| Using fixed-point iteration on a flexible-price/open-economy block | Contraction condition fails; no convergence | Switch to Newton/Broyden or restructure the block; report the method |
| Leaving decorative variables or duplicate definitional equations in the solver | Slow convergence, singular Jacobian, or equality loops | Reduce exact matches and decorative variables; detect equality loops as errors |
| Random expectation shocks without a fixed seed | Results cannot be reproduced or compared across scenarios | Set and report the seed, distribution, and draw count |
| Calling a numerically drifted baseline a "steady state" | The reported baseline is still moving | Repeat-solve to a stated tolerance and report the maximum change |
| Running no benchmark cross-check | Coding errors can pass internal accounting checks while changing behaviour | Compare with published table values or an analytical steady state |
| Ignoring central-bank profit remittance or interest on central-bank bills | Government and central-bank columns fail or use an inconsistent fiscal balance | Add both interest and remittance rows to budgets and TFM |

## Worked Examples

- **SIM:** [references/worked-example-sim.md](references/worked-example-sim.md) — BSM, TFM, equations, steady state, temporary fiscal shock, validation. Runnable: [references/sim_model.py](references/sim_model.py).
- **PC:** [references/worked-example-pc.md](references/worked-example-pc.md) — money plus government bills, a central bank, portfolio adding-up, interest on lagged bills, permanent interest-rate shock, validation. Runnable: [references/pc_model.py](references/pc_model.py).

Both scripts use only the Python standard library and print the baseline, shock path, and residuals:

```bash
python references/sim_model.py
python references/pc_model.py
```

They exit non-zero if any validation check fails.

## Reviewing an Existing SFC Model

When asked to audit or debug a model rather than build one:

1. Reconstruct its BSM, TFM, and revaluation matrix from the documentation or code; if it has none, say so as a finding.
2. Check sign conventions, row/column balance, stock-flow timing, and whether a redundant equation is named and excluded from the solver.
3. Count independent equations against endogenous variables; check for un-reduced definitional equalities, decorative variables, and equality loops.
4. Check the solver: method, tolerance, iteration counts, convergence failures, and whether flexible-price/open-economy blocks use a Jacobian-based solver.
5. Run the code and rebuild the matrices and hidden-equation residual from the output for every period and scenario. Compare the baseline with the published benchmark or an analytical steady state where one exists.
6. Report findings in severity order: accounting failure, equation-count or closure failure, timing error, solver/benchmark failure, calibration/data issue, presentation issue. Give the exact correction and the check that would catch it.

## Provenance

This skill is maintained in [VitaChaoyingQi/SFCModelling](https://github.com/VitaChaoyingQi/SFCModelling). It draws on the open-source implementations [brianr747/SFC_models](https://github.com/brianr747/SFC_models) and [kennt/monetary-economics](https://github.com/kennt/monetary-economics); what was adopted from each is recorded in [references/source-notes.md](references/source-notes.md). Both reference repositories are read-only sources; the skill's runnable examples are original implementations.
