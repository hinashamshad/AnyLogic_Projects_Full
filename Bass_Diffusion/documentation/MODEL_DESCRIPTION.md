# Bass_Diffusion: model description

Baseline sources: `data/source/Example2.1 巴斯扩散（SD）模型.pdf` (model) and `Example5.2 敏感性分析实验（巴斯扩散）模型.pdf` (sweep).
Model time unit: **year** (assumption; the guide says only "time unit"). Solver: Euler, fixed step 0.001, kept from the AnyLogic template.
The model was adapted from the public AnyLogic *NewProductDiffusion* model (the Big Book example), with the guide's equations and defaults.

## Stock and flow structure

```mermaid
flowchart LR
  PC[["PotentialClients<br/>initial = TotalPopulation"]] == "Sales" ==> C[["Clients<br/>initial = 0"]]
  AE((AdEffectiveness)) --> SA((SalesFromAd))
  PC --> SA
  C --> SW((SalesFromWOM))
  PC --> SW
  CR((ContactRate)) --> SW
  SF((SalesFraction)) --> SW
  TP((TotalPopulation)) --> SW
  TP --> PC
  SA --> S{{Sales}}
  SW --> S
```

| Element | Kind | Equation or value |
|---|---|---|
| `PotentialClients` | Stock | initial `TotalPopulation`; d/dt = −Sales |
| `Clients` | Stock | initial `0`; d/dt = +Sales |
| `Sales` | Flow PotentialClients → Clients | `SalesFromAd + SalesFromWOM` |
| `SalesFromAd` | Auxiliary | `AdEffectiveness * PotentialClients` |
| `SalesFromWOM` | Auxiliary | `Clients * ContactRate * SalesFraction * PotentialClients / TotalPopulation` |
| `TotalPopulation` | Parameter | 10000 |
| `AdEffectiveness` | Parameter | 0.015 |
| `ContactRate` | Parameter | 100 |
| `SalesFraction` | Parameter | 0.011 |
| `exportCSV` | Parameter | true (fixed to false in the sweep) |

Every reference in a formula has a dependency link, as the SD editor requires. Two causal-loop markers come from the template; they are annotations only.

## Presentation (Main)

- `stocksPlot`: time plot of PotentialClients and Clients, sampled every 0.1 year.
- `salesPlot`: time plot of Sales, SalesFromAd and SalesFromWOM.
- `adOffButton` ("Switch advertising OFF"): runs `set_AdEffectiveness(0);` and is enabled while AdEffectiveness > 0.
- `checks` text: PotentialClients + Clients, conservation error, current AdEffectiveness.

## Experiments

| Experiment | Type | Settings |
|---|---|---|
| `Simulation` | Simulation | stops at t = 10; fixed seed (the model is deterministic) |
| `AdEffectivenessSweep` | Parameter Variation | AdEffectiveness 0 to 0.20 in steps of 0.01 (21 runs); other parameters fixed; exportCSV = false; stops at t = 10; runs one at a time |

After each run, the sweep copies the run's `ClientsDS` and `SalesDS` (sampled every 0.1 year) into the experiment's plots `clientsPlot` and `salesPlot`. It also adds a point to `finalClientsPlot` (Clients at t = 10 against AdEffectiveness) and writes two CSV files.

**Fallback.** Example 5.2 uses the "Sensitivity Analysis" wizard. Here the sweep is a Parameter Variation experiment, the experiment class AnyLogic uses to store such sweeps. Its charts are filled by code, so it works without the wizard.

## CSV output (`results/anylogic/`)

| File | Written by | Columns |
|---|---|---|
| `bass_simulation_trajectory.csv` | Simulation, every 0.1 year (event `trajectoryExport`) | `time_year`, `potential_clients`, `clients`, `sales`, `sales_from_ad`, `sales_from_wom`, `ad_effectiveness`, `total` |
| `bass_sweep_final.csv` | Sweep, one row per run | `ad_effectiveness`, `clients_t10`, `potential_clients_t10`, `total_t10`, `max_sales`, `time_of_max_sales` |
| `bass_sweep_trajectories.csv` | Sweep, every 0.1 year of each run | `ad_effectiveness`, `time_year`, `clients`, `sales` |
