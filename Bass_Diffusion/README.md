# Bass_Diffusion: system dynamics market model (AnyLogic)

The course labs *07 系统动力学 · 市场模型实验* (Example 2.1) and *06 敏感度分析实验* (Example 5.2) as one complete AnyLogic project:
- native stocks and flows;
- two time plots and a button that switches advertising off;
- a 21-run sweep of AdEffectiveness;
- CSV result export, reference results and validation tools.

> **Status.** No one has opened, built or run `model/Bass_Diffusion.alp` in AnyLogic yet, because AnyLogic was not installed where it was produced. It has passed the static checks in `build/` (XML structure, plus compiling all of its Java code against API stubs). Those checks are not an AnyLogic build. Use `documentation/VALIDATION_PLAN.md` to record the first real run.

## Folder layout

| Folder | Contents |
|---|---|
| `model/` | `Bass_Diffusion.alp`: single-file ALP (AlpVersion 8.0.4; opens in AnyLogic 8.3 or newer), no external assets |
| `data/` | `parameters.csv`, `source_conflicts.csv`, `source/` (copies of Example 2.1, Example 5.2, the mind map and the exercise sheet) |
| `documentation/` | Model description and stock–flow diagram, run guide, validation plan, sources and assumptions |
| `results/anylogic/` | Empty until you run the model; the model writes its CSV output here |
| `results/reference/` | Euler reference of the same equations (Python, labelled as such), with a figure |
| `results/validation_record.csv` | Table to fill in after the first AnyLogic run |
| `scripts/` | `build_model.py`, `run_static_checks.py`, `bass_reference.py`, `compare_with_reference.py` |
| `build/` | `BUILD.md`, static check report, generated Java used by the check, checksums |
| `tools/` | `alplib.py`, `check_alp.py`, `requirements.txt` |

## Quick start

1. Open `model/Bass_Diffusion.alp`, then **Build** (F7).
2. Run **Simulation**. It stops at t = 10 years. Press **Switch advertising OFF** at any time to set AdEffectiveness to 0.
3. Run **AdEffectivenessSweep** and press **Run**. It makes 21 runs, AdEffectiveness 0 to 0.20 in steps of 0.01.
4. Run `python scripts/compare_with_reference.py` to compare the CSV output with the reference.

## Expected results

These come from the Euler reference in `results/reference/`, not from AnyLogic.

| Setting | Result |
|---|---|
| Default parameters | Clients(10) = 9989.34; Sales peaks at 2823.6 per year at t = 3.9 |
| Any parameters | PotentialClients + Clients stays at 10000 (largest deviation 3.5 × 10⁻¹¹) |
| AdEffectiveness = 0, no initial adopters | Clients stays at 0 |
| Sweep, AdEffectiveness 0.01 → 0.20 | The sales peak moves earlier: from t = 4.2 to t = 1.3 years |
