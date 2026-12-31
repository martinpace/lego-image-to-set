# Phase 21 · Single-cab pickup transfer protocol

## Outcome

Both runs rejected the layout before CAD generation. The [observations](pickup21-scene.json) record a visible bed to cab ratio of about 1.27, measured along the near side. The bed is farther from the camera. This ratio is a visual target with perspective uncertainty. The image digest differs from Phase 19.

Both runs chose a right-facing utility vehicle with one door row. Fitted tire diameters of 179.28 and 156.60 pixels gave axle estimates of 22.08 and 22.13 studs. Both fits reached the search ceiling of 108% of annotated tire height. The estimates share these fits, so their agreement offers limited independent evidence. The selected span of 22 plus ten studs of overhang yielded 32 studs versus the pre-run estimate of 34.

| Input | Hood | Bed | Side bays | Cab available | Cab minimum |
|---|---:|---:|---:|---:|---:|
| [Defaults](pickup21-default.json) | 10 | 8 | 3 | 14 | 15 |
| [Assisted](pickup21-assisted.json) | 10 | 14 | 1 | 8 | 9 |

The general side-window label expanded to three bays despite the evidence text describing one. The default bed would also be shorter than the cab. The assisted control retained its preregistered bed length when calibration shortened the chassis. The compiler validates remaining cab space after choosing the chassis. Neither case reached geometry, so silhouette, trim, mechanical checks and inventory are unscored. The existing required-feature vocabulary does not directly enforce a long bed or single cab. These were external criteria.

[Results](build/phase21/results.json) · [Evaluator](benchmark21.py) · [Regression log](build/phase21/regressions.log)

All 232 source pins verified before and after replay. Ten focused tests passed including the APC V2 comparison. The four remaining models matched byte for byte. Run `python benchmark21.py` and `python -m unittest test_synthesis test_body` in the frozen workspace. No image-specific adjustments were made after the first runs.

The [Phase 20 compiler pins](phase21-freeze.json) cover 232 files archived in build/phase21/baseline.zip. Keep the evaluator and new inputs outside that archive. Verify hashes before and after evaluation.

## Before compilation

Record the new image digest and dimensions. Exclude the Phase 19 crew-cab image by digest. Record facing, both visible near tire bounds, window and handle counts, the cab rear edge, hood break and bed end. Distinguish occlusion from absence. Estimate the visible bed to cab length ratio along the same side at belt height. Flag projection uncertainty. Record the expected silhouette and details before either run.

## Two independent checks

1. Use assisted observations and automatic body selection. Leave bed length, window count, row count and hood length at compiler defaults. Report unsupported requirements explicitly.
2. Use the same image, observations and wheel calibration with dimensions set from the recorded proportions. Freeze these values before the first run. Report this as an assisted control.

Compare facing, one cab row, a separate bed longer than the cab, and visible proportions against emitted geometry. Score trim separately. Flag unsupported details and any mismatch even when compilation succeeds. If rejected, retain the exact failure and leave absent CAD unscored. Do not tune on the test image.

Preserve byte comparisons for GT Grid, Roadside, APC V2, the military utility truck and the crew cab. Keep collision, assembly and physical verification separate from fidelity.
