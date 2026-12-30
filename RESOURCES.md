# Scene scale and resource study

Start with compare.html in the extracted archive. The 44 × 16 shell with all ground details is the leading dimensional candidate. Keep the 40 × 20 reference intact until matched-view comparison. The new option improves door and wheel ratios but the gable becomes relatively narrower. The 40 × 16 version saves another 74 pieces with the same accessories. Removing every optional ground detail saves only nine more.

| Scenario | Wall × shell | Display studs | Pieces |
| --- | --- | --- | ---: |
| Original | 40 × 20 | 56 × 39 | 1,640 |
| Minimum weighted mismatch | 44 × 16 | 60 × 35 | 1,520 |
| Shelf up to 56 × 35 | 40 × 16 | 56 × 35 | 1,446 |
| Up to 1,442 pieces | 40 × 16 | 56 × 35 | 1,442 |
| Minimum count in search | 40 × 16 | 56 × 35 | 1,437 |

The shelf, piece and $300 parts scenarios are illustrative. No owner budget is implied. The December 28, 2026 US snapshot covers 162 pieces and six of 54 variants for the leading option. Its $58.52 subtotal excludes 48 missing lines, fees, tax and shipping. All candidates lack complete prices. No dollar winner or current stock conclusion is supported.

## Method

[Resources](resources.py) compares arbitrary candidate inventories and measurements. Set exact part/color prices in cents. Partial sums can establish a budget violation but cannot qualify a candidate under a cost ceiling. A price check alone says nothing about availability. Separate flags retain negative listing evidence. The frontier minimizes piece count, display width, display depth and loss. A scenario can constrain those dimensions, variant count and cents, and minimize loss, pieces or complete parts cost.

The [ranch adapter](scale_study.py) regenerates three wall widths with two depths. It retains standard part sizes and moves the accessory targets with the facade and stair position. The shell depth and wall width change independently. The preserved subjects are the horse, saddle, casks, wheel and lamp. Each of three ground plates can independently omit its leaves and stones. F and L indicate full and reduced detail in that order. This gives 48 models. The original full-detail 40 × 20 output matches the prior vignette hash.

The [policy](ranch-resources.json) weights door height, gable width, main roof rise, wheel diameter and horse height by 2, 3, 1, 2 and 2. Divide the absolute deviation by the nearest target dimension. Use zero inside the plausible range. Targets come from the normalized elevation or the subject box relative to the wall. Assume the horse is magnified 1 to 1.8 times by foreground perspective. The same 44 × 16 candidate wins when fixing magnification at 1.25, 1.5, 1.8 or 2. These are sensitivity assumptions. For ranking add 0.08 times the fraction of modules simplified to the weighted mean. Ties favor fewer pieces then stable IDs.

Scores approximate proportions, with no camera calibration or inference of hidden depth. The taller roof of the original may still look better. Host round trip, digital support, connectivity and eight-stud bridge screens run for each shell. The leading host retains 103 partial bearings. Plate checks use the [assembly rules](ASSEMBLY.md). Detailed mesh and insertion reviews have not been repeated for the new widths. No physical trial.

## Reproduce

Generate the existing interpretation, scene and horse studies first. The last two commands use the printed study ID. The gallery expects the original ranch baseline in the search.

```powershell
$python=Join-Path (Split-Path (Split-Path (Split-Path (Get-Command node).Source))) 'python\python.exe'; & $python -B pipeline.py resources --source build/interpretation/977d8d3e136cea72/intent.json --view build/scene/5d835e869c11e367/scene.json --policy ranch-resources.json --snapshot barracks-us-20261228.csv --supplement build/matches/f171320f607b97df/option-1.ldr --prior vignette.json
.\review_resources.ps1 -Study d08c1f4bf444e367
python3.14.exe -B -S resource_review.py build/resources/d08c1f4bf444e367
```

The package checks all inventories against their CAD rows and reconciles the rendered subset against LeoCAD CSV exports. Each CAD file is a separate alternative. Never sum across candidate IDs.
