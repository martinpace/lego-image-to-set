# Timber ranch · 40-stud wall

Open review.html in the extracted package. Each depth folder contains a complete alternative. Do not combine their inventories. Use the step controls in LeoCAD to inspect model.ldr. The front has the steps, recessed entrance and horned ornament.

| Shell depth | Overall studs | Pieces | Variants | CAD steps | One assembly from | Partial bearings |
|---|---|---:|---:|---:|---:|---:|
| 20 | 56 × 32 | 1,611 | 40 | 138 | 16 | 103 |
| 16 | 56 × 28 | 1,417 | 41 | 125 | 15 | 98 |

The 40-stud wall is about 32 cm wide. With side canopies the display is about 44.8 cm wide. The longer option is about 25.6 cm deep, the shorter 22.4 cm. Both rise 66 plates (about 21.1 cm). These nominal dimensions omit tolerances.

## Recommendation

Use the 20-stud shell for visual development. Its fourth course of main roof slopes brings the main ridge to the base of the projecting gable. The shorter study saves 194 pieces and has a lower rear ridge. The original single view cannot decide true depth. The depth preference, 1,800-piece study ceiling and eight-stud bridge ceiling are engineering choices for this experiment. The owner specified the main wall width.

## Construction

- Staggered foundations interlock the side verandas, stair tongue and porch. Keep the initial rows flat while adding cross ties.
- A central bearing wall carries the roof. The front has a recessed four-stud door with a side-mounted metallic accent. The trans-brown panes, horizontal bars and vertical mullions preserve the one-to-three window pattern.
- Two low side roofs use overlapping long slopes. The main roof changes direction at the entry. A small right dormer has its own glazing and 45-degree cap. The taller porch uses a partly hollow gable, with cross ties spanning the junction to the main building. This is a stepped approximation of the valleys.
- The long porch headers span the wide entrance. Two courses of projecting brackets built from ordinary bricks reduce the open bearing gap from 12 to eight studs at the top. Press over the supports. The cantilevers and roof weight deserve a physical test.
- The skull is a stylized white head with real 13564 cow horns. Insert the stems sideways into the two outward-facing hollow studs of 87087, tips rising. Do not force the fit. The horn bounding boxes overlap the forehead tile at their extremes. The mesh check tests the swept boxes of every individual horn triangle to check that the raised tips clear the tile. The one-stud mounts are held together by the cap tile.

For the 20-stud study, check the door handle at step 47, porch headers at 101, roof junction at 110–112 and horns at 123. modules.csv groups work by component. steps.csv gives per-step quantities. The LDraw sequence is a digital build study. A printed manual has not been issued.

## Fidelity and limits

The projected window pattern, entrance, roof hierarchy and porch were carried over from the image interpretation. Timber color comes from tan, dark tan and reddish brown parts. Siding is approximated with brick courses. Posts are heavier than the reference, the gable is enclosed above the beam, and rails and trim are simplified. The rear and internal supports are inferred. The studio shader depicts smoked panes as dark surfaces. There is no fitted interior, loose clutter, terrain or horse.

Both options passed model round trips, inventory reconciliation, nominal support and connectivity checks, straight insertion screening and a strict triangle crossing scan. Partial support includes spans and intentional overhangs. These tests cannot prove real clutch, tolerance, deflection, finger access or transport safety. Do not lift by the gable or veranda. Test a porch section and the ornament before a full build.

The inventory uses LDraw files and colors. timber-history.csv records dated BrickLink references for added part/color families. For example, the [long roof slope](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3298&ccName=4216625), [long header](https://www.bricklink.com/v2/catalog/catalogitem.page?ccName=6527823&id=871&idColor=88) and [horn](https://www.bricklink.com/catalogItemIn.asp?P=13564&colorID=1&in=A) have historical evidence. Minor mold revisions may vary. Only six lines per model have prior US catalog prices. Missing prices are unknown, not zero. No complete estimate, ordering file, stock check or upload.

## Reuse and reproduction

The timber compiler reads the elevation from the previous interpretation, checks the supported topology and proportions, maps front openings to studs, and enables the right dormer and horn mount from their semantic types. It uses a centered entrance and a fixed eight-stud porch. Component functions in timber.py cover strip tiling, openings, posts, rails, side roofs, pitched planes and gables. The timber adapter in architecture.py supports 40, 44 and 48 stud widths and 16 or 20 stud depths. A separate test generates a 44-stud building with a different window arrangement, no dormer and no emblem. Other building types still require different adapters.

From the project root, with the previous interpretation available, run the following using the approved installation.

    python3.14.exe -B -S pipeline.py timber --source build/interpretation/977d8d3e136cea72/intent.json --policy ranch-policy.json
    ./review_cad.ps1 -Study af99abf5194ce45c -House
    ./review_mesh.ps1 -Study af99abf5194ce45c
    ./review_cad.ps1 -Study a830b963e40ec764 -House
    ./review_mesh.ps1 -Study a830b963e40ec764
    ./refinery_studio.ps1 -Study af99abf5194ce45c
    python3.14.exe -B -S timber_review.py build/timber/b9e155ed17e5a550

For changed inputs use the new IDs printed by the compiler. The current packaging command is for the two-depth ranch benchmark. Renders use LeoCAD and LDraw.org contributor geometry under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
