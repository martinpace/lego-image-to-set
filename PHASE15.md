# Phase 15 · Drivers beside a race car

**Full scene failed at camera calibration.** No race-car model was generated. Visual fidelity, human contact and mechanical performance for the requested scene remain unmeasured. This photograph tests a front three-quarter view outside the declared side-view range. It does not establish failure on another side profile.

[Private photo annotations](build/phase15/review.html) · [Results](build/phase15/results.json) · [Protocol](PHASE15-PROTOCOL.md) · [Freeze](phase15-freeze.json)

The manifest and local build/phase15/baseline.zip cover 198 existing root Python, PowerShell, C# and JSON files plus the protocol counted within that total. All were byte-checked against the archive after testing. The evaluator and new briefs are external to the freeze. Installed software and parts libraries were outside the snapshot. Previous backyard, courtyard and Roadside CAD hashes reproduced.

## Independent observations

The manually annotated photograph shows an enclosed black and yellow car with raised wing, green number 57 panel and two yellow-suited drivers together behind the visible flank. The car occludes their lower bodies. Precise hand contact and footing are uncertain. The illustrated observation scale is hypothetical. The private review embeds the original photograph.

| Side-view condition | Measured | Needed |
|---|---:|---:|
| Absolute vertical center difference | 157.99 px | Below 81.06 px |
| Absolute horizontal center difference | 140.37 px | Above 162.12 px |
| Assumed projection | 0.45 | 0.8 to 1 |

Both wheel fits used assisted boxes. Independently shrinking or expanding their edges by six pixels or leaving them unchanged, crossed with projection values 0.45, 0.8 and 1, gave 27 rejections including the baseline. These are sensitivity checks on one image. The separate legacy oblique estimator returned front right. Its length estimate depends on the assumed projection and is not validated here.

## Isolated control

The [control archive](build/composition/d0837b0092f3fa7e/draft.zip) uses the earlier convertible photograph, wheel calibration and two earlier subject boxes with the yellow driver palettes. Both figures stand in order on the near side. The target calls for far-side placement. Changing only the style string to request the closed race car left the control CAD byte-identical. Current composition has no explicit far-side, hand-on-hip, wing, closed roof or number-panel selection.

The control has 274 pieces, 31 variants and 35 groups. Two hair/head contacts, 64 shaft/bearing rotation detections and 91 pieces lacking positive supply evidence keep it on hold. Neither preassembled driver hit another subject in sampled insertion. No physical test or live inventory check was performed.

## Reproduction

Run python pipeline.py compose --source race15-brief.json for the expected side profile required rejection. Generate the isolated control with python pipeline.py compose --source pose15-brief.json. Run python benchmark15.py with both original Downloads photographs and prior regression artifacts available. The harness verifies the frozen sources and archive, replays the sensitivity cases, validates the control package, tests the style field and regenerates the three prior CAD hashes.
