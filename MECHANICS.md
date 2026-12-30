# Specialized connector and motion study

Open review.html locally. Use model.ldr for the full stationary study or mount.ldr for the horse alone. The part lists are LDraw inventories. The 170 diagnostic poses are independent tests. Never purchase their combined inventory.

## Ranch revision

The source is the [refined ranch](REFINEMENT.md). Of 18 combinations of base support, saddle height and orientation, three showed no strict surface crossings. The lightest clear solution adds four elements. Two 1 × 1 plates support the aligned hoof sockets. A 1 × 1 tile supports the third grounded hoof without forcing its 0.2 LDU center discrepancy onto a stud. A 1 × 2 plate between the body and the saddle lifts the front edge clear. The printed bridle stays on the horse.

For the 6 × 10 plate, count from the rear left as seen facing the house from the front. Put the two studded plates at column 4 row 5 and column 3 row 9 and the tile at column 4 row 7. Face the horse toward the house. Seat the spacer across the two back studs, then install the saddle with clips toward the tail. The four decorative pieces stay where they were. These are proposed placements. Stop if a connection requires force.

Historical catalog evidence checked 2026-12-29 covers the [tan plate](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3024&ccName=4159553), [tan tile family](https://www.bricklink.com/catalogItemIn.asp?P=3070&colorID=2&in=A) and [reddish brown spacer family](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3023&ccName=4211150). Exact underside revisions and live US supply remain unresolved.

The original 11 footplate and 34 saddle crossings reproduce in the control. Witness locations cluster at neighboring studs and the upper front edge of the saddle. Three studded supports still produce six crossings at the displaced socket. The revised stationary scene has zero strict crossings. Six vertical approach samples each for horse, spacer and saddle are clear. The house is unchanged. No claim is made about continuous insertion, clutch, stress, load, pose stability or physical proof.

## Reusable strategies

[Connector frames](connectors.py) pair a local point, directed axis and interface family. Define both axes in the same reference direction. Mating solves translation for a chosen proper rotation. Measure axial separation, lateral offset and angular mismatch independently. Reject foreign profiles and reflections. Tests include reversed orientation, incompatible parts and a deliberately offset wheel. The 0.21 LDU foot screen accommodates the source library discrepancy diagnostically. It is not a physical tolerance. New connectors need explicit profiles and reference dimensions.

[Fixtures](mechanisms.py) use the installed LDraw subpart frames for the hoof tubes, saddle studs, wheel pin, hinge fingers, Technic bore and clip. Sampling pivots around the transformed connector center preserves the interface. The fixtures demonstrate construction geometry only. The axle is unretained and the isolated hinge and clip do not constitute a supported vehicle.

| Mechanism | Sample domain | Finding |
| --- | --- | --- |
| 4488 and 4489a wheel | 0–355° every 5° | 48 of 72 poses have pin contact flags. No witness outside the pin zone or against the stand or light. |
| 4275b and 4276b hinge | −120° to 120° every 10° | Clear at sampled angles from −90° through 90°. Crossings at ±100°, ±110° and ±120°. Reserve stops inside the sampled range and test attached loads. |
| 3705 axle and 3700 round bore | 0–85° every 5° | 14 of 18 poses flagged at the bore. Add axial retention in a vehicle. |
| 30374 bar and 4085c clip | 0–85° every 5° | 12 of 18 poses flagged at the clip. Snap insertion and retention remain unknown. |

MeshReview retains its 0.05 LDU strict crossing test. It records one witness per flagged triangle pair in LDraw axes. Counts are not separate defects. The diagnostic band uses radius times cos(π/16) minus 0.01 through radius plus 0.01 over the nominal contact length. This models a faceted cylinder with 16 sides plus numerical allowance. Radius is 4 LDU for wheel and bar and 6 for axle. The pattern is consistent with tessellation but does not establish running clearance. All raw flags remain available. Sampling can miss between-pose interference, containment and coplanar overlap. Do not certify free motion from this screen.

## Reproduce with the approved local tools

Use the printed study ID for the scan and analysis stages.

```powershell
$python=Join-Path (Split-Path (Split-Path (Split-Path (Get-Command node).Source))) 'python\python.exe'; & $python -B pipeline.py mechanics --source build/refinement/86e8fc2523e265f8/scene/model.ldr
.\review_mechanics.ps1 -Study 485d054a15353674
& $python -B pipeline.py mechanics --source build/refinement/86e8fc2523e265f8/scene/model.ldr --prior build/mechanics/485d054a15353674
.\review_mount.ps1 -Study 485d054a15353674
& $python -B mechanics_review.py build/mechanics/485d054a15353674 build/refinement/86e8fc2523e265f8/scene/model.ldr
```

The diagnostic probes are translated into separate cells. Subtract the corresponding shift in frames.json from mesh-points.csv coordinates to recover the original pose. Group indices start at zero. The archive omits the large intermediate mesh files and the private reference.
