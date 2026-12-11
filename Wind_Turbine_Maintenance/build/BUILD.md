# Wind_Turbine_Maintenance: how the model file was produced and checked

## Origin of `model/Wind_Turbine_Maintenance.alp`
AnyLogic was not available when the project was produced, so the file was **written by `scripts/build_model.py`, not saved by the AnyLogic editor**.
The script copies element formats from public models that AnyLogic 8.2/8.3 saved (github.com/nitman118/AnyLogic-Models). Where possible it modifies a template model of the same lab; the guide's values and this project's additions are applied in code.

## Static checks (not an AnyLogic build)
`python scripts/run_static_checks.py` runs `tools/check_alp.py`:
1. XML parses; element Ids are unique; every SourceId/TargetId, statechart target, population presentation, generic-type reference, flowchart connector and experiment parameter Id resolves.
2. Every Java snippet in the model is extracted into `surrogate_java/Surrogate.java` and compiled with `javac` against stub classes that imitate the AnyLogic API members the model uses. This covers functions, state actions, guards, timeouts, rates, events, block parameters, chart and text expressions, and experiment code.

Last result (`static_check_report.txt`):
```
== Wind_Turbine_Maintenance.alp: XML parsed; reference check: OK
   javac on 61 extracted snippets + functions: OK
```
A compile pass shows that the code has no syntax or type errors against the stubs. It does not prove that the real AnyLogic API matches the stubs, and it says nothing about runtime behaviour.

## Real build (to do in AnyLogic)
Open `model/Wind_Turbine_Maintenance.alp`, accept any format update, press **Build** (F7), and record the result in `results/validation_record.csv`.

## Checksums
`checksums.sha256` lists SHA-256 hashes of the model and every other project file, taken when the package was made.
