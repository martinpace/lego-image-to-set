# Phase 16 · GT Grid

[Studio view](build/composition/ed69831d73773f33/hero.png) · [Assembly review](build/composition/ed69831d73773f33/assembly.pdf) · [Draft package](build/composition/ed69831d73773f33/draft.zip)

The [Phase 15 failure](PHASE15.md) became a development regression. The archived baseline stays in build/phase15/baseline.zip. No independent transfer score is claimed. Run python pipeline.py compose --source race16.json using the original Downloads image and configured local tools. Run python -m unittest test_gt_scene after publishing.

## Camera and design

The [brief](race16.json) reuses race15.json and its original photograph hash. Wheel boxes, front label, colors, body type, driver traits, poses and number were supplied in the brief. The new oblique branch estimates a projection factor from the mean ratio of visible wheel width to height. The geometric mean of the fitted diameters moderates near/far size differences. Corrected wheel spacing of 3.55 diameters selects a 16-stud wheelbase on a 30-stud chassis. The studio camera uses the projected wheel-center line and an offset for the visible tire plane. This heuristic assumes round wheels, level pavement and modest camera roll. It cannot recover hidden geometry or uniquely solve perspective.

The platform reuses the coupe chassis, bearing and roof geometry. Body options select a roofed cockpit, tinted windscreen, yellow and black stripes, green mirrors, optional raised rear wing and a green number panel with two printed silver digits. Roofed cars have open side windows. The platform supports 30 and 32 stud lengths. Only the selected model received full mesh and instruction checks. Printed digit design files must exist locally. A green number 57 is a CAD proposal. The green variants of the individual 5 and 7 tiles are unverified.

The two drivers have independent shoulders and hand transforms derived from the stock minifigure torso assembly. Each figure is counted as eight placements. The side and display height are explicit options. One to three standing adults can share one side. The ordering follows annotated horizontal positions. Two removable gray display blocks raise the drivers above the far flank. The blocks are a visibility compromise absent from the photograph. The figures rest loose on smooth tiles. The arm angle suggests a gesture without reproducing the exact hand placement. Sponsor graphics, honeycomb print, track background, hand on hip and hand on bodywork remain deferred. The new branch checks required features against emitted options, rejects conflicting requirements and rejects unhandled vehicle or driver fields. It does not parse arbitrary styling prose.

## Engineering evidence

The 360-piece connected hull plus glass, 18 running-gear pieces, 24 platform pieces and 16 driver components total 419 placements in 61 variants. The 52 assembly groups reconcile with the LeoCAD export and evidence table. The hull screen records 36 partial bearings and 16 single contacts. The wheel openings and wing warrant physical handling tests.

The audit sampled 415 insertion moves plus two preassembled driver paths. Ten internal figure insertion flags and two internal hair/head static pairs remain. No cross-subject or complete-driver path crossings were detected. The two deliberately blocked shaft controls were detected. There were 64 shaft/bearing rotation pair samples with crossings. No conclusion about free rolling, physical stability or durability follows from these screens.

Price snapshots cover 80 pieces. Another 160 have historical evidence only. The remaining 179 lack positive coverage. Do not use the partial subtotal as a purchase estimate. No live stock check, order or approval occurred.
