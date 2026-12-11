# Wind_Turbine_Maintenance: model description

Baseline: `data/source/10-风力涡轮机维护实验指导书.pdf`. Extra detail: `风车维护模型（智能体）.pdf`. Trend reference: `参考结果复现程序.py`.
Model time unit: **hour**. Space: continuous, 1000 × 600 px, scale 100 px = 10 km (stored as 10 000 m), so the area is 100 × 60 km.

## Agent types (7, within the PLE limit of 10)

| Type | Kind | Purpose |
|---|---|---|
| `Main` | top level | Environment, populations, parameters, statistics, charts, CSV export |
| `MC` (instance `center`) | single agent | Maintenance centre at (500, 300); FIFO lists `autoRequests` and `aviaRequests` (LinkedList&lt;ServiceRequest&gt;); `findTransport(request)` |
| `Turbine` (`turbines`, 10) | population, random layout | Statechart, scheduled-service event, request tracking, state colour |
| `Transport` | agent type only (parent) | Variables `type` and `request`; vehicle statechart |
| `Truck` (`trucks`, `nTrucks` = 5) | extends Transport | 50 km/h; `type = AUTO` |
| `Helicopter` (`helicopters`, `nHelicopters` = 2) | extends Transport | 200 km/h; `type = AVIA` |
| `ServiceRequest` | agent type only | Parameters `type` (option list `TransportType`) and `turbine`; variable `requestTime` |

Option list `TransportType`: `AUTO` (truck, scheduled maintenance) and `AVIA` (helicopter, emergency repair).

## Turbine statechart

```mermaid
stateDiagram-v2
  [*] --> Operating
  Operating --> ScheduledService: message "scheduled" / sendRequest(AUTO)
  ScheduledService --> Operating: message "serviced"
  Operating --> Failure: rate 1/MTTF
  ScheduledService --> Failure: rate 1/week()
  Failure --> afterRepair: message "repaired" / record failure-to-repair time
  state afterRepair <<choice>>
  afterRepair --> ScheduledService: activeAutoRequest != null
  afterRepair --> Operating: otherwise
```

- `Operating`, entry: `operating = true; waitingForService = false`.
- `ScheduledService`, entry: `operating = true; waitingForService = true`.
- `Failure`, entry: `operating = false; waitingForService = true; failTime = time(); sendRequest(AVIA)`.
- Event `scheduledRepair`: cyclic, first at `1 + getIndex()*day()` h, then every `serviceTimeout` (= `2*week()` = 336 h). If no scheduled request is open, it sends "scheduled"; otherwise it counts `nSkippedSchedules`.
- State colour (circle, radius 10): `operating ? (waitingForService ? yellow : green) : red`.

## Transport statechart

```mermaid
stateDiagram-v2
  [*] --> AtCenter
  AtCenter --> MovingToTurbine: message ServiceRequest / moveTo(turbine)
  MovingToTurbine --> Servicing: agent arrival
  Servicing --> MovingToMC: timeout (AVIA uniform(10,20) h, AUTO 10 h) / turbine.serviceCompleted(request); moveTo(centre)
  MovingToMC --> AtCenter: agent arrival
```

When it enters `AtCenter`, the vehicle takes the oldest waiting request of its own type (FIFO) and dispatches itself.

## Dispatch and request tracking

1. `Turbine.sendRequest(type)` creates a `ServiceRequest` and stores it as `activeAutoRequest` or `activeAviaRequest`. It then calls `center.findTransport()`, which looks for an idle vehicle of that type: one in `AtCenter` with `request == null`. If one is found, it is reserved at once (`t.request = r`) and receives the request as a message. Otherwise the request joins the FIFO list for its type.
2. When a job finishes, the vehicle calls `turbine.serviceCompleted(r)`, and the turbine acts only on the request that `r` is:
   - **Truck finished (AUTO):** clears `activeAutoRequest` and sends "serviced", which only ends `ScheduledService`. A truck therefore cannot end a failure.
   - **Helicopter finished (AVIA):** clears `activeAviaRequest` and sends "repaired", which only ends `Failure`.
3. This differs from the guide and its Python program, where the truck's "repaired" message also ended a failure.

## Statistics, displays and experiments

- `repairTimeData`: discrete statistics of failure-to-repair time.
- Population counts: `turbines.NOperating()`, `NScheduled()` and `NFailure()`; `helicopters.NActive()`; `trucks.NActive()`.
- Functions: `failureFraction()`, `helicopterUtilization()`, `truckUtilization()`.
- Charts: time stack chart of turbine states; time plot of active helicopters; text with mean failure-to-repair time, queue lengths, downtime and utilization.

| Experiment | Type | Settings |
|---|---|---|
| `Simulation` | Simulation | 8760 h; fixed seed 1; 100 model hours per second |
| `HelicopterComparison` | Parameter Variation with replications | nHelicopters 1 to 3 in steps of 1; nTrucks fixed at 5; 10 replications per setting; 8760 h; fixed experiment seed (each replication gets its own random stream); runs one at a time |

## CSV output (`results/anylogic/`)

| File | Written by | Columns |
|---|---|---|
| `wind_simulation_daily.csv` | Simulation, every 24 h | `time_h`, `operating`, `scheduled_service`, `failure`, `helicopters_active`, `trucks_active`, `queue_auto`, `queue_avia`, `repairs`, `mean_failure_to_repair_h`, `downtime_share`, `helicopter_utilization`, `truck_utilization` |
| `wind_helicopter_comparison_runs.csv` | HelicopterComparison, one row per replication | `helicopters`, `trucks`, `replication`, `repairs`, `mean_failure_to_repair_h`, `downtime_share`, `helicopter_utilization`, `truck_utilization`, `failures`, `scheduled_services`, `skipped_schedules` |
