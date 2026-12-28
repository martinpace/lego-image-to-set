# Brenodi barracks 03P | US sourcing review

**Recommendation** — Keep 03P as the procurement candidate and 03 as the visual benchmark. Both remain physically untested. The 03P model has a 40 × 40 stud footprint and 107 steps. Open model.ldr in LeoCAD and use steps.csv for the revised quantities. The original 110-page booklet belongs only to 03.

| December 28, 2026 | Original 03 | Candidate 03P |
|---|---:|---:|
| Pieces | 1,016 | 998 |
| US Pick a Brick lines showing PICK | 45 of 47 | 48 of 48 |
| Units on those lines | 958 | 998 |
| Listed parts subtotal | $198.63 partial | $205.47 |
| Mesh triangles | 792,576 | 793,224 |
| Piece pairs screened | 515,620 | 497,503 |
| Overlapping bounds | 1,521 | 1,505 |
| Expected connections | 1,519 | 1,503 |
| Strict surface crossings detected | 0 | 0 |

## Changes at the entrance and roof

The [Sand Blue 2 × 2](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3003&selectedElement=6506825) showed out of stock at $0.10. At steps 12, 23, 30, 37, 44, 51, 58, 63, 70 and 73 use one Sand Blue 2 × 4 running front to back on each side of the entrance. Each bridges two former bricks. At step 12 also place two 1 × 2s across the remaining square on each side. The 20 long bricks and four short ones cost $4.60. Splitting all 42 squares into pairs would cost $8.40 and introduce more seams. The program compares footprint, color and course height at each step.

The [black 92280](https://www.bricklink.com/v2/catalog/catalogitem.page?P=92280&ccName=4598528) has historical ID 4598528. Its design search returned no US results. That leaves availability unknown. At steps 83–84 use 16 [44861 thick clips](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=44861&selectedElement=6347310) at $0.14 each, $2.24 total. Clip toward the outside, stud inward. Both molds are distinct in the bundled library. The 4L rails remain centered across clips three studs apart at step 85. Test retention and snap force separately before any physical release.

## Cost and quantity risk

The two costs files record [US Pick a Brick](https://www.lego.com/en-us/pick-and-build/pick-a-brick) observations by design and selected color. Prices are integer US cents. PICK means the storefront offered a selection, with no assertion about requested quantities. Element and LDraw identities are cross-references by form and color. In particular, designs 44237, 92538, 93888, 21462 and 35386 correspond to model files 2456, 3006, 3007, 30374 and clear 3069b respectively. Groove revisions, underside details, finishes and production molds remain subject to confirmation. No part substitutions by a supplier are assumed.

| Priority lines to recheck | Quantity | USD |
|---|---:|---:|
| 6514224 transparent light blue tiles | 146 | 11.68 |
| 4211410 light gray slopes | 90 | 9.90 |
| 6187438 dark gray 2 × 8 bricks | 84 | 32.76 |
| 4211088 dark gray 1 × 2 bricks | 72 | 7.20 |
| 4210875 dark gray 2 × 6 bricks | 58 | 17.98 |

Reserve two clear tiles for step 90. Each of steps 78–81 uses 36. A supply of 110 covers three bays plus both lamps, leaving one bay short. Do not silently mix opaque tiles into a field. Recheck large plate pricing too. Nine 6 × 12 plates cost $16.29 and help bridge the structure.

The CSV and JSON drafts are equivalent alternatives for 03P only. Neither has been uploaded. No reservations or purchases. Totals exclude tax, shipping, fees and spares. The two subtotals cover different quantities, so their difference is not a savings estimate.

## How to interpret the geometry checks

MeshReview reads the original, unshrunk LeoCAD Wavefront exports. The audit checks file hashes, placement order against material and bounds, and the independent CAD inventory. Every pair with at least 0.05 LDraw unit overlap on all axes enters a bounding volume hierarchy test. A strict crossing requires both triangles to span the opposite plane and an edge to pierce the other triangle's interior, with a 0.05 unit margin (0.02 mm). Coplanarity, touching, containment, coincident edges and very small penetrations can escape this screen. A synthetic piercing must trigger it. Coplanar and touching controls must stay clear.

Interface CSV indices start at 1 in model order. All expected contact pairs overlap. The two extra pairs in 03P are 934/648 and 936/647 at step 89. Splitting each bracket by whole triangles gives a horizontal portion starting at height 280 above a plate reaching 276, a 4-unit gap. The flange starts exactly at forward coordinate 680 where the lower plate ends. This is flush with zero nominal lateral margin. Check seating by hand in a future trial.

The insertion screen sweeps each bounding box from above or from the front for side tiles against earlier non-mating pieces. The split boxes resolve the only two ambiguous paths. Mating pairs use the original socket, contact and spacing checks. This does not model hand clearance, snap deformation or clutch. Both designs connect from step 4 onward. Keep the first 30 plates aligned. The 31 partial bearings at steps 70, 73, 75 and 76 remain priorities for physical testing. Apply pressure above supports only. See validation.json for indices.

## Reproduction

From the project root with the original v3 output and its matching build mesh present, run these in order using the approved local tools.

    python3.14.exe -B -S supply_v3.py
    .\review_cad.ps1
    .\review_mesh.ps1
    python3.14.exe -B -S audit_v3.py
    python3.14.exe -B -S -m unittest

The audit reads a frozen local snapshot. Refresh evidence before relying on prices or quantities. LeoCAD 26.12 with the bundled LDraw.org Parts Library. Geometry by LDraw.org contributors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No source screenshot or library is distributed.
