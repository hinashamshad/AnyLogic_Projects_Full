# Bank_Queue: validation plan

Record each result in `results/validation_record.csv`. "Expected" values come from the lab guide or from the Python reference in `results/reference/`; they are not AnyLogic results.

## A. Opens and builds (not done yet)

| # | Check | Expected |
|---|---|---|
| A1 | Open `model/Bank_Queue.alp` | Opens. AnyLogic may offer to update the file from AlpVersion 8.0.4. Write down the AnyLogic version and edition. |
| A2 | Build (F7) | No errors in the Problems view |
| A3 | Run **Simulation** | Window opens; customers move along the ATM path and into the teller area |

## B. Routes and queue-full rule (run at least 8 model hours)

| # | Check | Expected |
|---|---|---|
| B1 | `to_atm / arrived` | About 0.5 (route split) |
| B2 | `left_after_atm / (left_after_atm + atm_to_tellers)` | About 0.7 |
| B3 | Both routes used | `to_atm > 0`, `to_tellers_direct > 0`, `atm_to_tellers > 0` |
| B4 | Teller queue never above 20 | `teller_queue_now ≤ 20` in every row |
| B5 | ATM queue never above 15 | `atm_queue_now ≤ 15` in every row |
| B6 | Balking happens at the tellers | `balk_tellers` grows: reference mean 14.75 by 8 h and 73 by 24 h |
| B7 | No runtime error "agent cannot be accepted" | None, because the check blocks route full-queue arrivals to the balk sinks |

## C. Statistics (compare with the reference, `scripts/compare_with_reference.py`)

Reference means over 20 replications from an empty bank (`results/reference/des_reference_hourly_summary.csv`):

| Metric | at 8 h (480 min) | at 24 h (1440 min) |
|---|---|---|
| Arrivals | 360.95 | 1085.00 |
| Balked at ATM | 0.5 | 2.1 |
| Balked at tellers | 14.75 | 73.00 |
| Average ATM queue length | 2.706 | 2.806 |
| Teller utilization | 0.975 | 0.991 |
| Mean time in system (min) | 26.194 | 31.259 |

One AnyLogic run is a single replication. The script flags any value outside mean ± 3 SD of the reference runs.

## D. Displays

| # | Check | Expected |
|---|---|---|
| D1 | ATM lamp | Red while a customer is at the ATM, green otherwise |
| D2 | Bar chart: teller utilization | Rises towards 1 |
| D3 | Bar chart: average ATM queue length | Between 0 and 15, near 2–3 |
| D4 | Time-in-system histogram | Two humps: short ATM-only visits, and long teller visits around 40–50 min (see the reference figure) |
