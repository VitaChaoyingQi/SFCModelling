# Godley–Lavoie Model Ladder

The Godley–Lavoie (G&L) textbook *Monetary Economics* builds SFC models in rungs: each model adds one accounting block and one or more behavioural equations. Use the smallest rung that answers the question, then extend only when needed.

Sources checked on 2026-12-28:

- [kennt/monetary-economics](https://github.com/kennt/monetary-economics) — Jupyter notebooks using `pysolve`, one notebook per chapter/model.
- [brianr747/SFC_models](https://github.com/brianr747/SFC_models) — Python package with sector/market objects that generate equations; `gl_book` contains textbook benchmark models.

## Main rungs implemented in this skill's reference code

| Rung | Model (G&L chapter) | What it adds to the previous rung | Checks that matter most | Where it is implemented |
|---|---|---|---|---|
| 1 | **SIM** (ch. 3) | Households, firms, government; one asset (money `H`); fixed prices; demand-determined output | Money row balance, TFM column balance, hidden equation `Hh = Hs`, steady state `Y* = G/θ` | `references/sim_model.py`; kennt `Chapter 3 Model SIM.ipynb`; brianr747 `gl_book` `SIM` |
| 2 | **SIMEX** (ch. 3) | Expected disposable income `YDe` in the consumption function (e.g. `YDe = YD(-1)`) | Expectation equation in the equation count; hidden equation; convergence from a zero or unfamiliar start | kennt `Chapter 3 Model SIMEX.ipynb`; brianr747 `gl_book` `SIMEX1` |
| 3 | **PC** (ch. 4) | Government bills `B`, central bank (`Bcb`, `Hs`), portfolio choice, interest on lagged bills | Bill and money BSM rows, portfolio adding-up (`Hh = V − Bh`), government and central-bank TFM columns, hidden `Hh = Hs` | `references/pc_model.py`; kennt `Chapter 4 Model PC.ipynb`; brianr747 `gl_book` `PC` |
| 4 | **LP** (ch. 5) | Long-term bonds with endogenous price `Pbl`, capital gains `CG`, expected returns and portfolio shares | Revaluation/stock-flow law with capital gains; bond market clearing; adding-up across bills, bonds, and money | kennt `Chapter 5 Model LP.ipynb` |
| 5 | **DIS** (ch. 9) | Production, inventories, bank loans and deposits, mark-up pricing, Haig–Simons income, adaptive expectations | Inventory and loan stock-flow laws; bank balance sheet; price/unit-cost consistency; initial values from analytical expressions | kennt `Chapter 9 Model DIS.ipynb` |
| 6 | **BMW** (ch. 7) | Capital stock, depreciation, investment function, bank loans and deposits, wage bill | Capital and loan stock-flow laws; bank balance sheet; investment/depreciation timing | kennt `Chapter 7 Model BMW.ipynb` |
| 7 | **OPEN** (ch. 6) | Two countries, exchange rate, exports/imports, gold reserves, central-bank balance sheets | Each country's BSM and TFM; external balance; central-bank gold/bill/money reconciliation | kennt `Chapter 6 Model OPEN.ipynb`; brianr747 external-sector example scripts |
| 8 | **GROWTH** (ch. 11) | Growth, inflation, equities, multiple assets, commercial banks, mark-up and wage dynamics | Ratios and relative deviations; growth-adjusted steady state; `if_true` switches and many simultaneous equations; large calibrated initial-value set | kennt `Chapter 11 Model GROWTH.ipynb` |
| 9 | **OPENFLEX** (ch. 12) | Flexible exchange-rate regime with two countries and portfolio allocation | Exchange-rate clearing; solver convergence (the notebook uses `method='broyden'`) | kennt `Chapter 12 Model OPENFLEX.ipynb` |

## Additional models in the reference repositories

The kennt repository also lists notebooks for REG, OPENG, OPENM, OPENM3, BMWK, DISINF1, DISINF2, INSOUT, INSOUTB, GROWTHB, OPENFIX, OPENFIXR, and OPENFIXG. The brianr747 repository's README and examples additionally cover REG/REG2 variants, external-sector models, and a gold-standard example. Check the notebooks and package tests directly before using their parameter values or expected outputs; this skill only reproduces SIM and PC in runnable form.

## How to use the ladder when extending a model

1. Identify which rung your question needs and which accounting block is missing.
2. Add the new BSM and TFM rows first, then the new stock-flow equations, then behaviour.
3. Redo the equation count and re-identify the hidden equation.
4. Calibrate initial stocks and a steady state; if the new block changes the steady state, recompute it rather than reusing the old values.
5. Re-run the validation gate in every period and scenario.
