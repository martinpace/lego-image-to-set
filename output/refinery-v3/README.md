# Brenodi Empire refinery / 03

Face the longest ramp. The six separators surround a ribbed central tower. The footprint stays at 48 × 48 studs (about 38.4 cm square) and the tower reaches 49 plates plus studs (about 15.8 cm). The model is a static digital study. Rear details, crown recess, piping and exact proportions are interpretations of one screenshot. Terrain is excluded.

| Measure | V2 | V3 |
|---|---:|---:|
| Pieces | 1,169 | 1,275 |
| Part and color combinations | 27 | 29 |
| Steps | 117 | 110 |
| One connected assembly from step | 11 | 72 |
| Partially supported placements | 16 | 28 |
| Longest bridged gap in studs | 4 | 4 |

## Construction

- Each housing uses four five-brick columns of reinforced round corners. Four curved slopes roll down from a vent strip. Keep the columns upright on a flat grid until the plates lock them together in steps 67–72. Keep each curved edge facing out. Stabilize the two front panels by hand when attaching the silver trim.
- The 28 long slopes overlap the preceding rows by one stud on the four wing noses. The shallow taper stays faceted. Two lengthwise ties beneath each side ramp carry the joint alongside the curved footings.
- The tower has cutaway corners and continuous ribs. Sixteen steep slopes form eight narrow peaks flanking the recessed crown. Match the studded ends in steps 107–108. The top and rear are inferred.
- Press only over supported rows at the pod caps and the six crown plates. Check the pipe bridges for flex, the 12 clipped bars for stress, and the removable trim for clearance before handling. Lift from the base.

## Evidence and limits

The first corner candidate produced 78 crossing pairs. Reinforced corners on square foundations still produced 24. Extending the curves to ground level and tying the caps across the columns resolved those conflicts. The extra loose sections are the main assembly tradeoff.

LeoCAD inventory, model and printed quantities agree for every step in the 113-page manual. The mesh scan found 1,843 matching contact pairs across 651,344 triangles, zero strict crossings and zero flagged non-mating insertion paths. The bearing analysis counts the diagonal sockets of 85080 and the high row of 15068. The full envelopes remain reserved. The grid, triangle and straight insertion checks cannot prove clutch, tolerance, clip deformation, finger access, strength or resistance to tipping. No physical test.

The December 28, 2026 US snapshot covers 1,087 pieces at $179.43 before fees, tax and shipping. This is a partial subtotal. Quantities and current availability are unverified. The remaining 188 pieces have historical catalog references in candidate-costs.csv. They comprise 120 reinforced corners (85080), 24 curved shoulders (15068), 28 long slopes (3298) and 16 steep slopes (60481a). The precise 60481a mold remains unresolved at family level. The 85080 element code is a historical candidate only. No complete estimate, ordering manifest or upload.

## Reproduction

From the repository root run refinery_v3.py, review_cad.ps1 -RefineryV3, review_mesh.ps1 -Projects refinery-v3, refinery_studio.ps1 -V3, refinery_steps.ps1 -V3 and refinery_v3_release.py in order using the existing project runtimes. The layout is inherited from refinery-v2-layout.json. The release checks model and render hashes before printing.
