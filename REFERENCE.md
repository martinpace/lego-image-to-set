# Reference image to industrial hall

Start with the **16-stud hall**. Open 16/model.ldr in LeoCAD. Its 52 assembly steps correspond to modules.csv. The three folders are separate interpretations of the same screenshot. The original V3PS and its booklet remain separate.

| Hall width | Full footprint | Wall courses | Pieces | Steps | Parts estimate |
|---|---|---:|---:|---:|---:|
| 12 | 24 × 36 | 4 | 390 | 43 | $67.97 |
| 16 | 32 × 36 | 6 | 577 | 52 | $104.55 |
| 20 | 40 × 36 | 8 | 777 | 60 | $144.62 |

Width is the selected scale across the central hall. Depth follows the number of roof fields. The three variants are independently quantized designs, so changing width does not rescale every feature equally. The historical estimates use the December 28, 2026 US snapshot. They exclude tax, shipping, fees and spares. No quantity confirmation, ordering or upload.

## Evidence and assumptions

The supplied 350 × 243 Brenodi screenshot is the real-image benchmark. The calibration marks roof, facade and sloping side planes by hand. The program samples each through a projective transform, taking 80 grayscale readings at each of 120 positions. It smooths adjacent values, requires a trimmed contrast range of at least 22 on a 255-point scale and counts runs of at least three samples above the midpoint. The front uses dark runs instead. See features.json for the measurements and the final choices.

- Five bright roof intervals drive five six-stud bays. Each contains backed light blue panels and raised frame trim. The older manually designed barracks interpreted four bays.
- Five bright side bands drive five pairs of stepped braces, evenly spaced on a two-stud grid. The opposite wall is inferred. Bright seams or shadow can affect counts.
- Apparent facade height divided by width is about 0.43. The projection is approximate. Courses snap to 4, 6 or 8 based on a brick height of 1.2 studs.
- The dark entrance is the least certain feature. Cargo obscures the right edge. The outer dark runs produced the maximum eight-stud opening at each scale. Review this before adopting a design. The compact variant particularly benefits from trying a six-stud entrance.
- The rear wall, internal spine, mirrored braces, centering, stairs, colors and construction details are design assumptions. The beach and cargo are omitted. This is a closed display shell. The generator targets a rectilinear hall with a repeated roof and optional bracing. Recognition has not been demonstrated on unrelated real buildings.

## Another reference

Use a clear three-quarter view with a visible roof and front. Open calibrate.html locally, select a JPEG or PNG, select width and click the planes in the indicated order. Untick the optional side to omit braces. Save the JSON. Use the same unmodified image and orientation. The page has no remote dependencies. The image remains local.

In the project root, use PowerShell and the existing bundled Python with Pillow. Substitute your local image and saved calibration paths.

    $runtime = Split-Path (Split-Path (Split-Path (Get-Command node).Source))
    $python = Join-Path $runtime 'python\python.exe'
    & $python -B pipeline.py image --source reference.jpg --view hall-view.json --snapshot barracks-us-20261228.csv

The printed ID identifies build/supports/ID. Inspect features.json before using the design. To correct a count, add a top-level field such as "override": {"bays":4,"opening":6} to a copy of the calibration and rerun. Measured and selected parameters remain separate. Valid widths are 12, 16 and 20. Choose 1–8 bays, 0–10 brace pairs within the available depth, 4/6/8 wall courses, and an opening of 0/4/6/8. Zero closes the facade. A blank or low-contrast roof needs an explicit bay count. Avoid using this template for irregular plans, spires or curved roofs.

The generator composes footings, perpendicular ties, optional treads, shell, front, stepped ribs, roof, caps and glazing. These are reusable groups of placements assembled in sequence. They are not necessarily detachable. Earlier layers support later ones. Interleaved tie bricks connect the side ribs into the hall. The spine supports roof joints. The source hash, per-step part quantities, placements, contacts, spans and local listing matches are exported. Unpriced combinations block the image build.

## Verification

The benchmark ran the nominal solver and independent local LeoCAD checks on all three sizes. The inventories agreed. No strict surface crossings or unresolved non-mating approach obstructions were detected. These tests cannot prove clutch, flex resistance, stability, finger room or exact physical fit. Support the foundation until it connects at step 6. Each model has 27 partial bearings. The eight-stud lintel span and roof seating merit special attention. Press above the supports. No physical build has been performed.

To regenerate the three scales, use the supplied screenshot path for $image and the Python runtime above.

    & $python -B reference_benchmark.py $image
    ./review_cad.ps1 -Study ID
    ./review_mesh.ps1 -Study ID

Run the two study commands for each printed ID. Then run the following.

    & $python -B reference_benchmark.py $image --pack
    python3.14.exe -B -S -m unittest

Only the supplied screenshot hash is accepted for the benchmark package. Other references use the image command above. The package excludes source imagery, OBJ meshes and the library. LeoCAD 26.12 with LDraw.org contributor geometry under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
