# Bass_Diffusion: sources, conflicts and assumptions

## Sources (copies in `data/source/` unless marked public)
- Example2.1 巴斯扩散（SD）模型.pdf: baseline model and defaults
- Example5.2 敏感性分析实验（巴斯扩散）模型.pdf: the sweep
- 基于系统动力学的市场模型 思维导图.jpg: workflow
- 基于系统动力学的市场模型 试题.docx: exercise sheet (confirms the WOM formula and the sweep direction)
- AnyLogic NewProductDiffusion model (public, Big Book example): template for the .alp structure

The named local lab guide sets model behaviour and defaults. Videos and mind maps were used only for layout and workflow. AnyLogic documentation (anylogic.help) was used to resolve API questions.

## Source conflicts (also `data/source_conflicts.csv`)

| Topic | Source A | Value A | Source B | Value B | Used | Reason |
|---|---|---|---|---|---|---|
| time unit | Example2.1 | "time unit" (none given) | - | - | year | label only; rates are per model time unit |
| sweep experiment type | Example5.2 | Sensitivity Analysis wizard | installed-version check impossible | - | Parameter Variation | same experiment class in the .alp; Big Book builds it as a Variation experiment |
| sweep parameter | exercise sheet Q6 | says sensitivity is NOT over ContactRate | Example5.2 | AdEffectiveness | AdEffectiveness | consistent |
| ContactRate default | Example2.1 | 100 | AnyLogic NewProductDiffusion template | 150 | 100 | guide |

## Implementation assumptions
- Model time unit is year (the guide gives none).
- The sweep is a Parameter Variation experiment that draws its own charts (fallback for the Sensitivity Analysis wizard).
- Euler integration with step 0.001 is kept from the template.
- The advertising button uses set_AdEffectiveness(0).

## What is and is not verified
- **Verified here:** the XML parses; Ids are unique; internal references resolve; all Java code compiles against AnyLogic API stubs (`build/static_check_report.txt`). The reference scripts reproduce the files in `results/reference/`.
- **Not verified:** opening, building and running in AnyLogic. The stubs may differ from the real API, and runtime behaviour has not been seen. See `documentation/VALIDATION_PLAN.md`.
