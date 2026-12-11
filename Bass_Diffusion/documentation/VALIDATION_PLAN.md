# Bass_Diffusion: validation plan

Record each result in `results/validation_record.csv`. "Expected" values come from the guide or the Euler reference in `results/reference/`; they are not AnyLogic results.

## A. Opens and builds (not done yet)

| # | Check | Expected |
|---|---|---|
| A1 | Open `model/Bass_Diffusion.alp` | Opens (may offer to update from AlpVersion 8.0.4); write down the AnyLogic version and edition |
| A2 | Build (F7) | No errors: no missing SD links, no unknown variables |
| A3 | Run **Simulation** | Plots animate; stops at t = 10 |

## B. Required checks

| # | Check | Expected |
|---|---|---|
| B1 | Population conservation | `checks` text: conservation error about 0; CSV column `total` = 10000 in every row (reference: largest deviation 3.5 × 10⁻¹¹) |
| B2 | Default adoption curve | Clients is an S-curve and Sales is bell-shaped (guide). Reference: Clients(10) = 9989.34; Sales peaks at 2823.6 per year at t = 3.9 |
| B3 | Zero advertising from time zero, no initial adopters | Sweep row AdEffectiveness = 0: clients_t10 = 0 (reference 0.0). Alternatively, set AdEffectiveness = 0 on the Simulation start page: Clients stays 0 |
| B4 | Advertising button | AdEffectiveness becomes 0 and SalesFromAd drops to 0. If pressed after word of mouth has taken over, adoption still completes ("the dynamics hardly change", guide) |
| B5 | Sweep | 21 runs; a larger AdEffectiveness gives an earlier and higher sales peak (exercise sheet Q9). Reference: peak at t = 4.2 for 0.01, t = 2.0 for 0.10 and t = 1.3 for 0.20 |

`python scripts/compare_with_reference.py` prints the largest difference between the AnyLogic CSV and the reference for B1, B2, B3 and B5. Both use the same equations and Euler step, so differences should be close to 0.
