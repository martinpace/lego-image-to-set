# Brenodi Empire refinery / 02

Face the longest ramp. The two forward pod clasps and silver shaft strip face you. Open model.ldr in LeoCAD or follow assembly.pdf. The footprint is 48 × 48 studs, approximately 38.4 cm square. The fin tips reach 49 plates plus exposed studs, approximately 15.8 cm. This is a static display model.

| Comparison | First study | Version 2 |
|---|---:|---:|
| Pieces | 575 | 1,169 |
| Assembly steps | 64 | 117 |
| Part and color combinations | 16 | 27 |
| Footprint in studs | 36 × 36 | 48 × 48 |
| Partial bearings | 6 | 16 |
| Longest bridge in studs | 2 | 4 |
| Historical US parts subtotal | $95.01 | $200.57 |

## Interpreting the reference

The four arm lengths, six pod positions and approximate vent distribution come from the first calibrated refinery study. This version is a deliberate architectural reinterpretation. The screenshot shows only one angle. Rear geometry, pipe routes and the recessed crown are inferred. I carried the stepped end treatment around to the hidden rear for consistency. The terrain is excluded. The pictured rounded containers become beveled, banded housings. The inclined faces use stepped slopes and tiles. The silver bars are straight sections with black fittings. There are no operable mechanisms or invented windows.

## Assembly notes

- Steps 1–11 form the foundation. Keep all 87 loose pieces of the ground course flat. Six-stud ties run back from the tips. Two transverse bricks lock the front and rear ramp ends. The contact graph becomes connected at step 11.
- Steps 12–51 build the ramp slopes, vents, lower collar and casing bands. Two forward pods have outward-facing 30414 mounts. Step 46 shows the face trim in elevation.
- Steps 67–72 place two 2 × 6 plates per pod across a two-stud gap. Each plate has eight supported positions. Press directly above the ends. Steps 73–79 add 24 thick clips and 12 bars. Align the centerlines. Press over the clips evenly and stop if the bar resists. Six bars run left to right and six run front to back.
- The tower has recessed fluting, corner ties and two pairs of side-mounted ingots. Follow the front elevations at 98 and 109. At 112 four crown plates have partial support over the shaft recesses. Press only on the marked bearings. The eight fin slopes point uphill toward the outside.

## Verification and limits

The 120-page booklet includes a cover, two inventory pages and 117 illustrated steps. The inventory pages and all printed step quantities were read back and checked against the model. LeoCAD independently exported 1,169 pieces. The original unshrunk mesh contains 665,444 triangles. All 1,774 pairs of overlapping bounding boxes matched expected contact pairs. The scan detected no strict surface crossings or unresolved insertion obstructions. These checks cannot establish physical strength, grip clearance, clip flex, containment or manufacturing tolerances. The model has not been physically assembled. Lift only with support underneath in any future trial.

The parts estimate uses the frozen December 28, 2026 US Pick a Brick snapshot. Check the 198 light gray slopes and 186 dark gray 2 × 8 bricks first. The latter account for $72.54. candidate-costs.csv gives the full breakdown. draft.csv is an offline element list only. No stock quantity confirmation, upload, tax, fees, shipping or spare pieces are included.

hero.png, plan.png and reverse.png are direct CAD views. studio-1920.png uses the local LeoCAD mesh, 64 samples per pixel, simulated materials and a 0.36 LDraw unit visual seam. The seam affects only the presentation render. Geometry by LDraw.org contributors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), LeoCAD 26.12. Source image and library excluded.

## Reproduction

Run in order from the project workspace in PowerShell using the approved local tools.

    python3.14.exe -B -S refinery_v2.py
    ./review_cad.ps1 -RefineryV2
    ./review_mesh.ps1 -Projects refinery-v2
    ./refinery_steps.ps1
    ./refinery_studio.ps1
    $runtime = Split-Path (Split-Path (Split-Path (Get-Command node).Source))
    $python = Join-Path $runtime 'python/python.exe'
    & $python -B refinery_release.py
    python3.14.exe -B -S -m unittest

The generator uses the fixed refinery-v2-layout.json. The release script checks model, CAD, mesh and stage identities before packaging build/refinery-v2.zip.
