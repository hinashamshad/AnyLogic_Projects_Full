# Bank_Queue: sources, conflicts and assumptions

## Sources (copies in `data/source/` unless marked public)
- 05-银行排队系统实验指导书.pdf: baseline (all values)
- 银行排队模型思维导图.png: workflow and layout only (its values conflict)
- 银行排队题.doc: exercise sheet (conflicting delay values)
- AnyLogic Bank tutorial model (public): template for the .alp structure

The named local lab guide sets model behaviour and defaults. Videos and mind maps were used only for layout and workflow. AnyLogic documentation (anylogic.help) was used to resolve API questions.

## Source conflicts (also `data/source_conflicts.csv`)

| Topic | Source A | Value A | Source B | Value B | Used | Reason |
|---|---|---|---|---|---|---|
| arrival rate | 05-银行排队系统实验指导书.pdf | 0.75 /min | 银行排队模型思维导图.png | 2 /min | 0.75 /min | guide is the baseline |
| ATM queue capacity | guide | 15 | mind map | 20 | 15 | guide |
| ATM service time | guide | triangular(1, 2, 4) | mind map; 银行排队题.doc | triangular(0.5, 1.5, 1); sheet calls 1 the mean | triangular(1, 2, 4) | guide; AnyLogic triangular() treats arguments as min/mode/max in any order |
| teller service time | guide | triangular(3, 5, 20) | mind map | triangular(2, 6, 4) | triangular(3, 5, 20) | guide (note: with 4 tellers this overloads the tellers) |
| split after ATM | guide | 70 % leave / 30 % to tellers | mind map | no split | 70/30 | guide |
| full queue | guide | not defined | - | - | balk and count | needed: AnyLogic stops with an error when a full queue is pushed |
| 3D animation | guide | 3D ATM, tables, people | task | simple animation | 2D shapes | avoids external 3D asset files |

## Implementation assumptions
- Arrivals at a full queue balk and are counted; they are not in the time-in-system histogram.
- Run length is not set (as in the guide); compare at fixed model times (e.g. 8 h, 24 h).
- 3D objects and the 3D window were removed; the animation is 2D.
- Teller queue capacity, ATM queue capacity and the number of tellers are Main parameters, so they can be changed in the experiment.

## What is and is not verified
- **Verified here:** the XML parses; Ids are unique; internal references resolve; all Java code compiles against AnyLogic API stubs (`build/static_check_report.txt`). The reference scripts reproduce the files in `results/reference/`.
- **Not verified:** opening, building and running in AnyLogic. The stubs may differ from the real API, and runtime behaviour has not been seen. See `documentation/VALIDATION_PLAN.md`.
