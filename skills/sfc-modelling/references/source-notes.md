# Source Notes: Open-Source SFC Frameworks

These notes record what was inspected in two public repositories on 2026-12-28 and what the skill adopts from each. Both repositories are read-only references; they are not modified, and their code is not bundled here. The runnable examples in this skill (`references/sim_model.py`, `references/pc_model.py`) are original implementations of the published Godley–Lavoie equations.

## brianr747/SFC_models

- URL: <https://github.com/brianr747/SFC_models>
- Commit inspected: `32f8869efccb5dbd3e18de3f33340ef436095372` (2019-09-23)
- License: Apache License 2.0 (stated in the README and source headers)
- What it is: a Python framework that builds SFC equations from `Country`, `Sector`, and `Market` objects and cash-flow registrations, then solves the resulting system iteratively. `sfc_models/gl_book` implements Godley–Lavoie textbook models (SIM, SIMEX1, PC, and REG variants per the README) with `expected_output()` values used for tests against book tables.
- Mechanisms worth borrowing:
  - **Equation generation from accounting links**: sectors register flows; equations are generated for income, financial assets, and markets. The implication for review is to audit that every registered cash flow appears in both counterparty columns with an explicit income classification.
  - **Equation reduction (`EquationParser.EquationReduction`)**: `FindExactMatches()` substitutes exact definitional equalities (`x = t`) into other equations and `MoveDecorative()` removes variables no equation depends on; it raises `ValueError` on equality loops such as `x = y` and `y = x`. The skill's Step 3 now requires the same reduction and loop check.
  - **Initial steady-state calculation**: the solver supports a separate initial steady-state phase (`ParameterSolveInitialSteadyState`, `ParameterInitialSteadyStateErrorToler`) and stores time series for the initial state; this is the basis for treating initialization as its own phase.
  - **Solver failure taxonomy**: `ConvergenceError` and `NoEquilibriumError` are distinct exceptions; the skill's Step 6 now asks for the same distinction.
  - **Benchmark tests**: `gl_book` models carry expected values tied to Godley–Lavoie tables, and the repository has a test suite; the skill's validation gate now includes a textbook/reference benchmark check.
- Not adopted: the package API, variable naming scheme (`HH__F`), and generated-equation implementation are specific to this framework and are not reproduced.

## kennt/monetary-economics

- URL: <https://github.com/kennt/monetary-economics>
- Commit inspected: `16a6f6e41dd8cb8a134da118880435d5788d452b` (2022-06-30)
- License: MIT License
- What it is: Jupyter notebooks implementing the models from Godley and Lavoie, *Monetary Economics* 2e (2012), specified with the `pysolve` package. Model variables and parameters are declared with `model.var(...)` / `model.param(...)`, equations are added as strings with lag notation `X(-1)`, and the system is solved period by period.
- Mechanisms worth borrowing:
  - **Model catalogue**: notebooks cover SIM, SIMEX, PC, LP, REG, OPEN, OPENG, OPENM, OPENM3, BMW, BMWK, DIS, DISINF1, DISINF2, INSOUT, INSOUTB, GROWTH, GROWTHB, OPENFIX, OPENFIXR, OPENFIXG, and OPENFLEX. `references/model-ladder.md` summarises the rungs covered by this skill.
  - **Steady state by repeated solve**: notebooks repeatedly call `solve(...)` and stop when `is_close(previous, current, atol=...)`; this is the numerical counterpart of the analytical steady state used in this skill's reference scripts.
  - **Initial values as expressions**: `set_values()` accepts lists of `(name, expression)` pairs, and notebooks supply analytical starting values (for example DIS's `UC = W/PR`, `NHUC = (1 + sigmat*Rlbar)*UC`, `P = (1 + phi)*NHUC`, `YDkhs = alpha0/(1 - alpha1 - alpha2*sigmat*UC/P)`). The skill's Step 5 now asks for documented analytical initial guesses.
  - **Solver method depends on the block**: OPENFLEX solves with `method='broyden'`, whereas the simpler stationary models use default iteration. The skill's Step 6 now explicitly allows and asks for a Jacobian-based method when fixed point is not a contraction.
  - **Shock inventory and seeds**: notebooks shock `G`, `Rbar`, `phi`, `sigmat`, `alpha0`, `omega0`, `eps0`, and expected-income parameters; the PC notebook uses random expectation shocks with `random.seed(6)`. The skill's Step 7 now asks for a shock-family checklist and fixed seeds.
  - **Publication-style diagnostics**: notebooks plot demand versus holdings (`Hd` vs `Hh`), first differences, portfolio shares, and income versus consumption; the skill's validation and shock-reporting guidance keeps levels, shares, and first differences in view.
- Not adopted: the `pysolve` dependency, notebook code, and parameter files. The skill's runnable examples use only the Python standard library and the published G&L equations.
