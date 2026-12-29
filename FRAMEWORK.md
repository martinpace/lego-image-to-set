# Architectural design framework · Version 1

Open review.html in the extracted package. Each design folder contains the editable brief, candidate metrics and decision data, the selected study in LDraw, CAD views, model-derived inventory, steps, module labels, dated US prices and engineering checks. The studies await creative review. They do not supersede the detailed Barracks 3PS or Refinery V3P, and their older ordering files and booklets do not apply to these studies.

## Results

The two source runs re-read the supplied screenshots with the existing manual calibrations. The chosen baseline placements and step sequences match the earlier parametric studies exactly. Each constrained revision changes only the requirements. The depot is an additional composition exercise without a third screenshot.

| Study | Feasible / tested | Pieces | USD | Stud footprint | Longest bridge | Partial bearings |
|---|---:|---:|---:|---:|---:|---:|
| Barracks | 6 / 9 | 577 | 104.55 | 32 × 36 | 8 | 27 |
| Barracks up to $90 and 28 studs wide | 3 / 9 | 483 | 82.88 | 28 × 36 | 8 | 27 |
| Refinery | 12 / 12 | 575 | 95.01 | 36 × 34 | 2 | 6 |
| Refinery up to 570 pieces and 32 studs deep | 2 / 12 | 566 | 93.56 | 36 × 32 | 2 | 6 |
| Depot | 3 / 3 | 551 | 98.66 | 28 × 30 | 6 | 32 |

The barracks keeps five glazed bays, five pairs of ribs and the eight-stud entrance width. Lowering the walls also lowers the lintel above the fixed steps. Check that tradeoff in the compact front view. The shorter refinery retains six pods, the wing arrangement and shaft height. When ramp ends disconnect, the radial adapter retries with crosswise 2 × 8 bricks and longer longitudinal ties. The depot uses the same hall components at two heights with a shared bottom course. Seven plates cross the common seam.

The grid checks run on all generated candidates. Only the five selected studies received independent LeoCAD inventory, mesh and straight insertion checks. The five exported meshes had zero detected strict crossings and zero flagged non-mating insertion paths. Long spans, finger access, loading, clutch and assembly stability still need physical evaluation. In particular, the barracks retains an eight-stud lintel span. Prices use the December 28, 2026 US catalog snapshot and exclude fees, tax and shipping. Full quantities and current stock are unverified.

## Writing a brief

Start with design-barracks.json, design-refinery.json or design-depot.json. The existing image command also emits intent.json with the source digest, assumptions and measured or inferred parameters. Each brief has five fields.

- version is 1. reference records provenance. The source image stays local.
- volumes holds named architectural components. One root is required. A hall has width, courses, roof bays, side braces and front opening. A tower has courses, a crown, window rows and four directional wings with lengths, roof forms, paired pod flags and vent counts. A right_of relationship joins up to four unbraced halls on the same rear line. The compiler tiles the shared foundation across joints. Arbitrary angles and mixed tower/hall joins are outside this version.
- choices lists permitted changes. Unlisted features stay fixed. Each entry contains a dotted path starting with a volume name, an ordered list of values including the starting value and a positive weight. One position away from the start costs one weight unit. The combined search is limited to 256 combinations.
- requirements is a set of hard constraints with an optional ranking objective. Unknown keys fail. An empty set uses the supplied geometry.

| Key | Meaning |
|---|---|
| min_pieces, pieces | Inclusive lower and upper piece counts |
| budget_cents | Maximum parts subtotal in integer US cents |
| width_studs, depth_studs | Maximum overall grid footprint including projecting features |
| height_plates | Nominal maximum body height excluding exposed studs |
| bridge_studs, partial_bearings | Maximum unsupported bridge and count of partially supported placements |
| exclude_parts | List of LDraw part stems to exclude |
| objective | fidelity, cost or pieces |

The default fidelity ranking minimizes the weighted distance from the brief, then price and piece count. It does not measure pixel similarity. Cost and pieces rank by the respective quantity first. Hard limits always apply. Missing or unselectable catalog mappings, failed connections and failed poses cannot win. The search does not infer new construction families or relax constraints. Infeasible studies emit the decision report and no model.

## Reproduction

Run from the repository root. Saved briefs use the standard Python runtime, with no image or network dependency.

    python3.14.exe -B -S pipeline.py design --source design-barracks.json --snapshot barracks-us-20261228.csv
    python3.14.exe -B -S design_benchmark.py

To compare with a previous study, edit a copy of the brief and pass --prior build/supports/ID. The parent ID records the earlier decision without rewriting it. The decision ID depends on the brief, catalog, search results, selected geometry and parent. No approval transfers to a revision. Selection is a technical recommendation only. Creative approval remains with the owner in conversation. No release, uploads or orders are triggered.

For the optional image replay, use the existing project runtime with Pillow and a local folder containing the original empiresmod_brenodi_barracks.jpg and empiresmod_brenodi_refinery.jpg. The study checks both image identities and both baseline models.

    $runtime = Split-Path (Split-Path (Split-Path (Get-Command node).Source))
    $python = Join-Path $runtime 'python/python.exe'
    & $python -B design_benchmark.py --images "$HOME/Downloads"
    ./design_views.ps1
    python3.14.exe -B -S design_review.py
    python3.14.exe -B -S -m unittest

The last three commands use the approved local LeoCAD installation for views and the existing mesh scanner, package build/design-review.zip, then run regressions. The archive omits private images, library files and intermediate meshes. LeoCAD exports use LDraw.org contributor geometry under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
