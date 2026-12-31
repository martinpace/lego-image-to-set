# Phase 19 · Pickup transfer test

[Plan](phase19-plan.json) · [Brief](pickup19.json) · [Assisted regions](pickup19-scene.json) · [Measurements](build/phase19/results.json) · [Frozen files](phase19-freeze.json)

**Failed at wheelbase selection.** The Phase 18 compiler selected the utility family and estimated the front on the left. It emitted no pickup CAD. Silhouette and detail scores remain unassigned. No fallback, engineering release, instructions or purchasing artifacts were produced.

## Test design

Before the first compile, 226 root source and data files were archived in build/phase19/baseline.zip and the expected outcome and scoring criteria recorded. The evaluator compares both current and archived bytes to the pins. The original image stays local. Wheel regions and visible details were annotated manually. Width, cabin and deck height are design assumptions. The two side windows and single aerial are explicit settings. The visible rear rail supports a separate low bed, but its interior is obscured.

## Findings

| Measurement | Result |
|---|---:|
| Fitted near front and rear tire diameters | 617 and 444 px |
| Center separation in mean tire diameters | 1.774 |
| Mean wheel aspect used for projection | 0.633 |
| Implied wheelbase with eight-stud tires | 22.41 studs |
| Closest platform | 20 studs |
| Residual in tire diameters | 0.301 |
| Required residual | below 0.250 |

Moving each tire box edge inward or outward by 12 pixels independently per wheel, including unchanged bounds, gave nine combinations. All missed the threshold, spanning 22.13 to 23.43 studs. The minimum narrowly exceeds the 22-stud cutoff. These are model estimates. The differing apparent tire sizes make a single projection factor uncertain. This test does not establish the real wheelbase.

The pickup run stopped before body construction. As a separate diagnostic, adding each of three requirements individually to the known military truck brief returned `unmet truck requirements` for cargo bed, crew cab and running board. Two window bays alone do not establish a two-row cab. Extending wheelbase options alone would leave these requirements unresolved.

## Regression and replay

All 193 prior tests passed. GT Grid, Roadside, APC V2 and the military utility truck matched prior CAD byte for byte. All 226 frozen files verified after evaluation. Run these from the Phase 18 workspace with the original local inputs and previous build outputs.

```powershell
python benchmark19.py
python -m unittest discover
```

Phase 20 should test longer chassis options against perspective uncertainty and build independent cab, bed and side-step geometry. Preserve this rejection as the baseline and reserve a fresh image for the next transfer test.
