# SFCModelling

Agent Skills for Stock-Flow Consistent (SFC) macroeconomic modelling.

## Skills

- [`sfc-modelling`](skills/sfc-modelling/SKILL.md) — build, simulate, and review SFC models with transaction-flow and balance-sheet matrices, explicit redundant equations, stock-flow timing, equation reduction, solver diagnostics, and periodic validation. Includes runnable Godley–Lavoie SIM and PC reference models.

## Reference material

- [`references/worked-example-sim.md`](skills/sfc-modelling/references/worked-example-sim.md) — SIM worked example; runnable [`sim_model.py`](skills/sfc-modelling/references/sim_model.py).
- [`references/worked-example-pc.md`](skills/sfc-modelling/references/worked-example-pc.md) — PC worked example with bills, central bank, portfolio choice, and an interest-rate shock; runnable [`pc_model.py`](skills/sfc-modelling/references/pc_model.py).
- [`references/model-ladder.md`](skills/sfc-modelling/references/model-ladder.md) — the Godley–Lavoie model ladder and what each rung adds.
- [`references/source-notes.md`](skills/sfc-modelling/references/source-notes.md) — notes on what is drawn from the open-source SFC frameworks checked on 2026-12-28.

## Using the skill

Load [`skills/sfc-modelling/SKILL.md`](skills/sfc-modelling/SKILL.md) in any Agent Skills-compatible client, or point an agent at that file when asking it to build or audit an SFC model.

## Running the reference models

Both scripts require only the Python 3 standard library:

```bash
python skills/sfc-modelling/references/sim_model.py
python skills/sfc-modelling/references/pc_model.py
```
