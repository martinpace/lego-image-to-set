# Brenodi Empire Refinery 03P

Start with assembly.pdf and model.ldr. Place the longest wing toward you. The 48 × 48 stud footprint, wing slopes, rolled corners, curved shoulders, ribbed tower and 49-plate fin height carry over from V3. The pipes rise one plate (3.2 mm) to clear the independent caps. Rear details remain inferred from the single reference.

## Two views of the same assembly

The manual and model.ldr have 147 detailed steps. The six pod files are subsets already included in the inventory. Build them off the chassis, in the orientation shown. Keep the eight loose stacks of one pod on a flat 6 × 6 grid until its three cap plates go on. Hold the front panel while adding each silver clasp. Keep the center below the blue tie open. The blue tie spans the two-stud gap.

| Housing | Manual preassembly | Manual docking | installation.ldr |
|---|---|---:|---:|
| 1 | 51–59 | 60 | 51 |
| 2 | 63–71 | 72 | 54 |
| 3 | 75–82 | 83 | 57 |
| 4 | 86–93 | 94 | 60 |
| 5 | 97–104 | 105 | 63 |
| 6 | 108–115 | 116 | 66 |

Lower each pod to the table alongside its pier. Keep two studs of horizontal clearance between their top support rows. Attach both long plates across the gap. Each engages four studs at either end. Support the plates while fitting clips, then press both ends of each pipe together. Lift from underneath. Avoid carrying the model by a pod.

The main chassis connects at step 10. In installation.ldr each prebuilt pod and its two locking plates enter together. The chassis stays connected after step 10 through all 97 installation steps. The detailed sequence shows temporary loose subassemblies until the last docking at step 116. V3 connected at step 72 with all its corners built in place. The improvement concerns the working chassis and the number of loose stacks handled together. Both V3P files have identical ordered part placements.

## Cost and structure

| Measure | V3 | V3P |
|---|---:|---:|
| Pieces | 1,275 | 1,262 |
| US parts estimate on common prices | $200.03 | $186.28 |
| Partial bearings | 28 | 46 |
| Longest bridge in studs | 4 | 4 |

Four corner posts and intermittent pairs of crossbeams replace solid infill inside the 8 × 8 core. Side-wing ties cross the lower joints. Saving 59 long 2 × 8 bricks alone removes $23.01. Other changes including shorter posts, pod ties and docking hardware bring net savings to $13.75 (6.9%). See comparison.csv for all deltas. Partial bearings increased. Press only over the ends of the internal beams, pod ties, bridge plates and crown. Test flex and rocking before moving any real build.

The 2026-12-28 US Pick a Brick snapshot covers 30 design/color lines. Four newly checked listings cover 188 units and add $20.60 to the previously partial V3 estimate. The other 26 lines reuse the same dated local catalog. See candidate-costs.csv for links and prices. The fin listing confirms design 60481 and color, but does not specify the internal stud holder revision modeled by 60481a. Verify that detail before purchase. The local draft.csv reconciles all quantities. Stock at full quantity, checkout, fees, tax and shipping are unverified. No list was uploaded.

LeoCAD exported 594,028 triangles and 1,663 matching contact pairs. The scan found zero strict crossings or flagged insertion paths. These checks cannot establish clutch, flex, tolerance, handling or finger clearance. No physical test.

## Reproduction

Use the existing project runtimes and run refinery_v3p.py, review_cad.ps1 -RefineryV3P, review_mesh.ps1 -Projects refinery-v3p, refinery_steps.ps1 -V3P, refinery_studio.ps1 -V3P and refinery_v3p_release.py in order. Run python3.14.exe -B -S -m unittest for regressions.
