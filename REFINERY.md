# Brenodi refinery | Second image benchmark

Open refinery/model.ldr in LeoCAD. The 36 × 36 stud envelope includes the ramp ends. The tower is 34 plates high before exposed studs. Follow the long ramp toward the fluted face. The hero and plan are direct CAD views. The base comes together at step 6. Keep the first 51 bricks flat while installing the cross bonds.

| Digital check | Barracks hall, 16 studs wide | Refinery |
|---|---:|---:|
| Pieces | 577 | 575 |
| Steps | 52 | 64 |
| Part and color combinations | 19 | 16 |
| Partial bearings | 27 | 6 |
| Longest single-piece bridge, studs | 8 | 2 |
| Mesh triangles | 413,668 | 311,000 |
| Strict crossings detected | 0 | 0 |
| Historical US parts subtotal | $104.55 | $95.01 |

The buildings differ in geometry and scale. The counts compare pipeline coverage and do not establish relative physical strength. Both estimates use the December 28, 2026 local US snapshot, excluding shipping, tax, fees and spares. No current stock or quantity confirmation.

## What the image contributed

I selected the radial template and marked the shaft, candidate pod centers and two surface strips in the supplied 350 × 280 screenshot. The architecture, lengths, arm orientations, roof types, connector paths, color scheme and approximate placement of the six pods are design interpretations. The image does not reveal the whole rear. A short flat rear service wing is inferred. The beach, trees, cliff and sky are excluded.

- **Connected volumes.** Four wings project from a common foundation. The shaft rises five brick courses above the shoulder, based on the marked height-to-width ratio at ten studs wide. Six pod centers passed the local darkness test. Two unmarked positions remain empty. The pod detector checks a seven-pixel square at each marked center. It cannot discover unmarked pods or disambiguate shadows on its own.
- **Roofs.** Three stepped ramp ends, a level rear termination, flat equipment caps, sloping shoulders and a recessed crown with four raised fins exercise different roof modules. The configuration selects them explicitly. Surface profiles supply the vent counts.
- **Asymmetry.** Front, right, rear and left use 1, 2, 2 and 1 pods. The front ramp is longer than the rear. Comparing occupied stud positions at the bases of courses with their left-to-right reflection leaves 256 of 3,432 unmatched. This does not measure fine surface texture.
- **Windows.** No regular window rows were detected on the shaft. Grilles on the wings represent possible equipment slots. The window-control folder is a separate synthetic test and is not a reconstruction of the screenshot. Two rows of two dark rectangles produced four transparent tiles on side studs. A striped control produced no rows. These tests cover repeated enclosed panes on an approximately frontal wall. They do not establish recognition accuracy for real glazed buildings.

The sensitivity CSV shifts all sampling regions by two pixels in each cardinal direction. All five runs agreed on five shaft courses, six marked pods and zero window rows. The front vent estimate varied from two to three and the right from zero to one. The right sampling strip includes a broad shadow. The chosen two front and one right vents are tentative.

## Engineering evidence

The 23 inter-module contact pairs are listed in interfaces.csv. Each pod connects through 16 nominal stud contacts at the foundation and four at its raised shoulder link. The partial bearings at steps 43–48 are six 2 × 6 plates with eight supported positions apiece. Press at their ends. Their two-stud spans are intentional. Inventory, transformed part bounds and assembly order were checked against the local LeoCAD export. All 801 overlapping bound pairs matched expected contacts. The surface and insertion screens cannot establish hand access, stress, clutch, tipping, small penetrations or real-world fit. Both studies remain physically untested.

## Reuse

The image command now dispatches on the view file's family. Existing hall calibrations still use the original workflow. For a radial building edit refinery-view.json in a copy. The hall calibration page does not author this template. Use source pixel coordinates at the stated size. The shaft is a left, top, right, bottom rectangle. Arms run front, right, rear, left. Each has a nominal length of 6, 8, 10 or 12, a ramp or flat termination, two optional pod centers in the local wing frame, and an optional strip of four ordered corners. A ramp adds two studs. The crown accepts fins or flat. Window rows are limited to two panes per row and three rows. Unsupported layouts fail validation. To edit the generated design, add an override object with selected parameter keys from features.json. The arms value replaces the whole list.

    $runtime = Split-Path (Split-Path (Split-Path (Get-Command node).Source))
    $python = Join-Path $runtime 'python\python.exe'
    & $python -B pipeline.py image --source $image --view refinery-view.json --snapshot barracks-us-20261228.csv

For benchmark reproduction set $image to the provided refinery JPEG and run the following from the project root. Run the two CAD commands separately for each printed ID.

    & $python -B refinery_benchmark.py $image
    ./review_cad.ps1 -Study ID
    ./review_mesh.ps1 -Study ID
    & $python -B refinery_benchmark.py $image --pack
    python3.14.exe -B -S -m unittest

The package excludes the source image, part library and OBJ intermediates. LeoCAD 26.12 and LDraw.org contributor geometry under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
