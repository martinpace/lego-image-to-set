# Phase 22 · Single-cab pickup

[Side view](build/composition/3dcdfa6338a167bc/hero.png) · [Rear view](build/composition/3dcdfa6338a167bc/rear.png) · [LeoCAD](build/composition/3dcdfa6338a167bc/model.ldr) · [Assembly review](build/composition/3dcdfa6338a167bc/assembly.pdf) · [Draft package](build/composition/3dcdfa6338a167bc/draft.zip)

The [Phase 21 rejection](PHASE21.md) is now a development regression. Both the [default](pickup21-default.json) and [assisted](pickup21-assisted.json) inputs produced identical CAD. The package records the default run. The [comparison](build/phase22-comparison.json) records both searches.

## What changed

The [optimizer](proportions.py) uses annotated cab and bed boxes when the mean tire aspect is at least 0.8. More oblique views retain the earlier calibration because visible box widths can include the front face. Window count follows the single or crew cab label when glazing is present. This assumes one bay per row. Contradictory explicit counts fail.

The search combines even axle spacing from 14 to 30 studs, front overhangs of 5 or 7, rear overhangs of 5, 7 or 9, hood lengths of 6, 8 or 10 and even cargo lengths from 4 to 16. Explicit dimensions restrict the search. Both wheelbase estimates must be within two studs. Candidates need room for the glazing, pillars and doors. Bed-to-cab ratio must be within 20% of the observed ratio. The score sums absolute errors in studs for wheelbase, rear overhang, cab and bed, with a half-weight preference for the shorter nose. Ranked layouts undergo connection and support checks until one passes. Full mesh, budget and insertion checks apply to the selected model.

| Run | Combinations | Dimensionally feasible | Selected hood / cab / bed |
|---|---:|---:|---|
| Default | 1,134 | 12 | 10 / 10 / 14 |
| Assisted | 54 | 7 | 10 / 10 / 14 |

The axle centers remain at 5 and 27 studs. Increasing the rear overhang to seven studs yields a 34 by 14 stud body before protruding trim. A 14-stud bed divided by a 10-stud cab gives 1.40. The manually recorded reference ratio was 266/209, or 1.27. Relative error is about 10%. Both wheel fits reached the prior tire search ceiling. Agreement between the runs does not resolve that shared measurement uncertainty.

## Visual and engineering review

The right-facing red pickup has one side bay and one handle per side, a separate recessed bed, black mirrors, straight black arch accents, a dark grille and no running board. Light gray approximates the silver bumper. The rear and bed interior are assumptions. The real vehicle's rounded arches, silver grille surround, badges and door seams are simplified or absent. The doors and tailgate are fixed.

The [report](build/composition/3dcdfa6338a167bc/report.json) covers 516 placements, 43 variants and 62 assembly groups. The connected 490-part hull has 70 partial supports and six single contacts. No static or insertion crossings were detected over 512 moves. Both blocked controls triggered. Rotation still flagged 64 shaft-to-bearing pair-angle samples. Free rolling, load capacity and physical assembly remain unverified.

[Supply evidence](build/composition/3dcdfa6338a167bc/supply.csv) has snapshot prices for 118 pieces totaling $28.48, historical evidence for 70 and no positive coverage for 328. Full price and availability are unknown.

## Replay

Run the default export once because both inputs share the same model directory. The [tests](test_proportions.py) compare the assisted CAD in memory, check perturbed proportions and incompatible requirements, and verify the previous archive and delivery.

```powershell
python pipeline.py compose --source pickup21-default.json
python -m unittest discover
```
