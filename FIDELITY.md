# Matched-view ranch assessment

Open the private review.html locally. Set CAD opacity to zero to see the screenshot, then increase it and switch designs. Toggle the reference roof guide and landmark boxes. Hide the photo at full opacity to inspect CAD alone. The HTML embeds the supplied screenshot. Keep it local.

| Wall × shell | Pieces | Roof error, pixels | Mean architectural box overlap | Mean prop box overlap | Weighted loss |
| --- | ---: | ---: | ---: | ---: | ---: |
| 40 × 20 original | 1,640 | 60.7 | 39.9% | 15.4% | 0.4839 |
| 44 × 16 scale study | 1,520 | 41.1 | 37.3% | 13.4% | 0.4934 |
| 40 × 16 compact | 1,446 | 53.5 | 39.9% | 15.4% | 0.4820 |

Use the compact study as a starting point for revisions. At the nominal camera it preserves the original facade and prop scores, improves the upper outline and saves 194 pieces. The 44-stud study remains useful for the roof, door and skull. Its earlier [scale score](RESOURCES.md) measures dimensions without testing location or overlap. The visual ranking is sensitive to the viewpoint. At focal lengths of 1,500, 1,900 and 2,600 pixels the winners are 44, 40 compact and 40 compact respectively. Differences are small. No CAD revision is promoted automatically.

## Shared design issues

- The screenshot shows a shaded porch with thin posts and rafters. The broad solid gable face and thick supports obscure that depth in the models. Explore a recessed infill or braced open frame. Keep the load path to both porch posts and retest roof bearings, seams, clearance and insertion before accepting changes.
- The compact model's horn assembly is roughly 80 pixels too high at the primary view. Lowering it toward the crossbeam and reducing its span deserve a trial. Preserve the white accent.
- Wheel and lantern boxes have zero intersection with the annotated targets across all three nominal views. Moving the equipment toward the right post or onto a rebuilt porch interface could improve placement. Preserve stair access. Casks sit low and left. The horse is partly cropped, so the visible box cannot establish its full size.
- Broad brick courses lose the fine siding rhythm. Test narrow horizontal courses selectively on visible walls. Posts and roof appear dark relative to the reference and the siding is light. Lighting confounds direct color choices.
- About 62% of the bank's in-frame projected pixels remain visible. This is a CAD occlusion diagnostic. Recognition by a person still needs visual review.

## Method and limits

The reusable [metric layer](fidelity.py) accepts tagged images, projected coverage bit masks, observed landmarks, surface patches and a traced upper profile. The [adapter](fidelity_study.py) maps the timber parts and last three module steps to semantic groups. These rules apply to this assembly family. A new subject needs its own correspondence rules and observations. No raw-image classifier is implied.

The camera places the wall edges at x=282 and 1444 and the floor at y=665. A front-parallel pinhole approximation uses an assumed vanishing point of (934,390). All variants use the same pixel anchors. Width determines the scale in pixels per stud. The original field of view, tilt and depth are unknown. Pixel guides in [the configuration](ranch-fidelity.json) are assisted estimates. The clipped gable peak is extrapolated and clamped.

The renderer expands local LDraw triangle geometry and compares reciprocal depth at each pixel. Transparent parts are opaque for this screen. The displayed seam outlines are excluded from palette calculations. Visibility divides visible pixels by projected pixels within the frame. Occlusion within the same group is ignored. The roof measure averages absolute vertical error across the traced upper silhouette and divides by frame height for scoring. It does not assess the entire foreground mask.

Architectural and prop losses each average one minus visible bounding-box intersection over union. Empty matches receive full loss. Color loss compares 19 marginal RGB quantiles per channel between four reference samples and visible CAD material groups under simple directional shading. Divide by 255 and average. The weighted mean gives roof, architecture, props and color weights of 2, 3, 2 and 1. These are judgment calls. Pixel errors and box losses have different typical ranges. This score is neither a probability nor an engineering check.

## Reproduction

After the [resource study](RESOURCES.md), run locally with bundled Python, Pillow, NumPy, PowerShell and the installed LDraw library.

```powershell
$python=Join-Path (Split-Path (Split-Path (Split-Path (Get-Command node).Source))) 'python\python.exe'; & $python -B pipeline.py fidelity --source "$HOME/Downloads/rdr2_house.jpg" --view ranch-fidelity.json --prior build/resources/d08c1f4bf444e367
```

The output directory contains the private review, three CAD-only PNGs and results.json with digests, settings and all nine evaluations. No project data is sent externally.
