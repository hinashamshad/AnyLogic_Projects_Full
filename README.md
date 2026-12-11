# AnyLogic course projects: full versions

Three independent AnyLogic projects. Each opens on its own and has its own experiments and the same folder layout:

```
<Project>/
  README.md        what the project is, quick start, expected results
  model/           <Project>.alp  (single-file AnyLogic model, no assets)
  data/            parameters.csv, source_conflicts.csv, source/ (lab guide copies)
  documentation/   MODEL_DESCRIPTION.md, RUN_GUIDE.md, VALIDATION_PLAN.md, SOURCES_AND_ASSUMPTIONS.md
  results/         anylogic/ (model output), reference/ (Python reference + figure), validation_record.csv
  scripts/         build_model.py, run_static_checks.py, *_reference.py, compare_with_reference.py
  build/           BUILD.md, static_check_report.txt, surrogate_java/, checksums.sha256
  tools/           alplib.py, check_alp.py, requirements.txt
```

| Project | Lab | Method | Experiments |
|---|---|---|---|
| `Bank_Queue` | 05 银行排队 | Discrete event (Process Modeling Library), minutes | Simulation |
| `Bass_Diffusion` | 07 市场模型 + 06 敏感度分析 | System dynamics, years | Simulation (t = 10), AdEffectivenessSweep (21 runs) |
| `Wind_Turbine_Maintenance` | 10 风力涡轮机维护 | Agent-based with statecharts, hours | Simulation (8760 h), HelicopterComparison (3 × 10 runs) |

**Status.** None of the models has been opened, built or run in AnyLogic yet, because AnyLogic was not installed where they were produced. All three pass static checks (XML integrity, plus compiling all model Java against AnyLogic API stubs), and their reference scripts reproduce the stored reference results. To finish validation:
1. Open each model in AnyLogic 8.3 or newer and build it (F7).
2. Run its experiments.
3. Run `scripts/compare_with_reference.py`.
4. Fill in `results/validation_record.csv`.
