# Bank_Queue: model description

Baseline source: `data/source/05-银行排队系统实验指导书.pdf`. Model time unit: **minute**. Library: AnyLogic **Process Modeling Library** (PML).
The model was adapted from AnyLogic's public *Bank* tutorial model (the lab guide is a translation of that tutorial), with the guide's values and the additions listed below.

## Agent types

| Type | Role | Contents |
|---|---|---|
| `Main` | Top level | Flowchart, animation, charts, parameters, counters, CSV export |
| `Customer` | Entity created by `source` | Parameters `enteredSystem`, `startWaiting`; small blue circle |
| `Teller` | Resource unit of `tellers` | Small green square |

## Flowchart

```mermaid
flowchart LR
  source["source<br/>0.75 /min"] --> so{"selectOutput<br/>p = 0.5"}
  so -- "true (ATM)" --> ac{"atmQueueCheck<br/>queue.size() &lt; 15"}
  so -- "false (tellers)" --> tc
  ac -- yes --> q["queue<br/>capacity 15"] --> atm["ATM (Delay)<br/>triangular(1,2,4)"] --> aa{"afterATM<br/>p = 0.7"}
  ac -- "no: full" --> b1(["balkATM"])
  aa -- "70 %: leave" --> s1(["sinkAfterATM"])
  aa -- "30 %" --> tc{"tellerQueueCheck<br/>service.queueSize() &lt; 20"}
  tc -- yes --> sv["service<br/>queue 20, triangular(3,5,20)<br/>resource: tellers (4)"] --> s2(["sink"])
  tc -- "no: full" --> b2(["balkTellers"])
```

| Block | Class | Key settings |
|---|---|---|
| `source` | Source | rate 0.75 per minute; new agent `Customer`; on exit `enteredSystem = time()` |
| `selectOutput` | SelectOutput | probability 0.5; true → ATM route |
| `atmQueueCheck` | SelectOutput | condition `queue.size() < queue.capacity` |
| `queue` | Queue | capacity `atmQueueCapacity` (15); animation on `path` |
| `ATM` | Delay | `triangular(1, 2, 4)` min, capacity 1; animation on `point` |
| `afterATM` | SelectOutput | probability 0.7; true → `sinkAfterATM` |
| `tellerQueueCheck` | SelectOutput | condition `service.queueSize() < tellerQueueCapacity` |
| `service` | Service | queue capacity `tellerQueueCapacity` (20); delay `triangular(3, 5, 20)` min; resource pool `tellers`; animation in `waitingArea` and `customerPlaces` |
| `tellers` | ResourcePool | capacity `nTellers` (4); unit `Teller`; home `tellerPlaces` |
| `sink`, `sinkAfterATM` | Sink | add `time() - enteredSystem` to `timeInSystemDistr` |
| `balkATM`, `balkTellers` | Sink | count balked customers |

AnyLogic's `triangular()` accepts its three arguments in any order and treats them as min, mode and max. So `triangular(1, 2, 4)` means min 1, mode 2 and max 4.

## Rule when a queue is full

The guide does not say what happens when a queue is full. Without a rule, AnyLogic stops with an error when an agent is pushed into a full queue. So a check block sits in front of each queue:

- An arriving customer who finds 15 people waiting for the ATM leaves through `balkATM`.
- A customer who finds 20 people waiting for the tellers leaves through `balkTellers`. This applies whether they come straight from the entrance or from the ATM.
- Balked customers are counted (`nBalkATM`, `nBalkTellers`) and are **not** in the time-in-system histogram.

## Statistics and displays

| Display | Expression |
|---|---|
| Bar chart "Teller utilization" | `tellers.utilization()` |
| Bar chart "Average ATM queue length" | `queue.statsSize.mean()` |
| Histogram "Customer time in system (min)" | `timeInSystemDistr` (served customers) |
| Histogram "Waiting time distribution" | `waitTimeDistr` (ATM queue wait, from the tutorial) |
| Text block | route counters, balk counters, the three statistics above |
| ATM lamp | red while the ATM is busy (`ATM.size() > 0`) |

## Parameters (Main)

| Name | Default | Meaning |
|---|---|---|
| `atmQueueCapacity` | 15 | Customers who can wait for the ATM |
| `tellerQueueCapacity` | 20 | Customers who can wait for the tellers |
| `nTellers` | 4 | Number of tellers |
| `exportCSV` | true | Write `results/anylogic/bank_simulation_hourly.csv` |

## CSV output

`results/anylogic/bank_simulation_hourly.csv` gets one row per model hour (cyclic event `hourlyExport`), plus one each time you press the export button. The columns are:

- `time_min`, `arrived`
- `to_atm`, `to_tellers_direct`, `left_after_atm`, `atm_to_tellers`
- `served_atm_only`, `served_tellers`
- `balk_atm`, `balk_tellers`
- `atm_queue_now`, `teller_queue_now`
- `atm_queue_mean`, `teller_utilization`
- `time_in_system_mean_min`, `time_in_system_n`

The path is relative to the model's folder (`model/`), which is AnyLogic's working folder. The first write prints the full path in the console.

## Load check (from the guide's values)

| Station | Arrival rate | Mean service | Offered load | Servers |
|---|---|---|---|---|
| ATM | 0.75 × 0.5 = 0.375 / min | (1+2+4)/3 = 2.33 min | 0.875 | 1 |
| Tellers | 0.75 × (0.5 + 0.5 × 0.3) = 0.4875 / min | (3+5+20)/3 = 9.33 min | 4.55 | 4 |

The tellers' offered load (4.55) is more than the 4 tellers can carry. Their queue therefore fills, and balking is part of normal operation. The Python reference agrees: teller utilization reaches 0.99 and about 73 customers balk at the tellers in 24 h. AnyLogic's original tutorial used teller triangular(2.5, 6, 11) (mean 6.5 min, load 3.2), which is not overloaded.

## Animation

The animation is 2D only:
- **ATM queue:** dashed `path`.
- **ATM:** `point`, with a lamp.
- **Tellers:** rectangle nodes `waitingArea`, `customerPlaces` and `tellerPlaces`, with attractors.

The tutorial's 3D objects and 3D window were removed so that the project needs no asset files.
