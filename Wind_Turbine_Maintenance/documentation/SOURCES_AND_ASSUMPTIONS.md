# Wind_Turbine_Maintenance: sources, conflicts and assumptions

## Sources (copies in `data/source/` unless marked public)
- 10-风力涡轮机维护实验指导书.pdf: baseline (all values and logic)
- 风车维护模型（智能体）.pdf: implementation detail (its fleet values conflict)
- 参考结果复现程序.py: trend reference only
- 风力涡轮机维护思维导图.png, 风力涡轮机维护实验测试题.docx: workflow and checks
- AnyLogic models from github.com/nitman118/AnyLogic-Models (Big Book chapter 4 maintenance model, 8.3.1 option-list model): element formats

The named local lab guide sets model behaviour and defaults. Videos and mind maps were used only for layout and workflow. AnyLogic documentation (anylogic.help) was used to resolve API questions.

## Source conflicts (also `data/source_conflicts.csv`)

| Topic | Source A | Value A | Source B | Value B | Used | Reason |
|---|---|---|---|---|---|---|
| truck speed | 10-风力涡轮机维护实验指导书.pdf | 50 km/h | 风车维护模型（智能体）.pdf | 5 | 50 km/h | baseline guide |
| helicopters | baseline guide | 2 at 200 km/h | second PDF | 1 at speed 20 (at creation step) | 2 at 200 km/h | baseline guide |
| who ends a failure | guide stage 4 and its Python program | any "repaired" message, also from a truck | task statement | scheduled completion must not clear a failure | request tracking | task requirement |
| after repair with scheduled service pending | guide | back to Operating | model logic | back to ScheduledService | ScheduledService | keeps the pending request and its 1/week failure rate |
| option list vs enum | guide | option list TransportType | - | - | option list (AlpVersion 8.3.1) | as guide |
| nTrucks 1,2,5 variation | guide stage 7 (optional) | suggested | - | - | not a separate experiment | change nTrucks in HelicopterComparison or Simulation |

## Implementation assumptions
- A completed job clears only its own request; a truck cannot end a failure (task requirement).
- After an emergency repair, a turbine with an open scheduled request returns to ScheduledService.
- A scheduled cycle that comes due while the previous scheduled request is open is skipped and counted.
- A vehicle is reserved the moment it is dispatched, so two simultaneous requests cannot claim the same vehicle.
- Truck/helicopter 3D models are replaced by 2D shapes.
- HelicopterComparison uses a fixed experiment seed; each replication still gets its own random stream. If an edition refuses replications, run it without them and change the seed by hand.

## What is and is not verified
- **Verified here:** the XML parses; Ids are unique; internal references resolve; all Java code compiles against AnyLogic API stubs (`build/static_check_report.txt`). The reference scripts reproduce the files in `results/reference/`.
- **Not verified:** opening, building and running in AnyLogic. The stubs may differ from the real API, and runtime behaviour has not been seen. See `documentation/VALIDATION_PLAN.md`.
