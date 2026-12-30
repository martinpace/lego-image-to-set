# Northern Faction APC · Wheel systems

Extract systems.zip and open review.html. Select one model. Gear files repeat the wheel parts and bearings for inspection. The separate seated figure is excluded. The screenshot, camera assumptions and initial cabin layout are inherited from V2. Neither candidate is an approved physical build.

| Measure | V2 | Independent | Through |
| --- | ---: | ---: | ---: |
| Pieces | 626 | 490 | 480 |
| Variants | 53 | 58 | 58 |
| Grid parts with partial support | 53 | 49 | 53 |
| Priced units | 249 | 175 | 175 |
| Historical evidence only | 199 | 139 | 127 |
| Unmatched units | 178 | 176 | 178 |
| Priced subset USD | 37.34 | 34.44 | 34.44 |

## Choice

Prefer the independent version for the mechanical benchmark. Four short shafts allow different wheel speeds in principle. The simpler through version uses two continuous shafts. Neither steers. The two layouts share the same wheel centers and tread. Both fit the removable 30-part roof and the seat. Retain the through version where minimizing pieces matters most.

The selection engine first filters by reach, end stops, friction and two bearings per shaft. The 3749 and friction 43093 pins reach only 99.5 LDU at this bearing face. The existing rim hub reaches 136.5. A 3706 stub has room for one bearing with this stop stack. These exclusions apply to the chosen wheel and track. The 44294 and 50451 layouts survive. A requested layout preference takes priority. Automatic mode compares complete prices when available, otherwise unmatched unit counts, then piece count. Of the wheel system parts, 16 independent and 18 shared have no matching evidence. Neither system has complete prices. The choice is sensitive to catalog coverage.

Fit the two bearings per independent wheel before closing the deck. Preassemble the shaft and inner bush through the bearing pair off the vehicle, install on the floor, then add the outboard spacers, tire and rim, and final bush from outside. Leave one LDU either side of the bearing pair. Shaft ends extend only 0.5 LDU beyond the bushes. End chamfers, friction and creep under load need real handling tests. Check that the inner stops stay in place before closing the deck. Steps in the files are inspection groups.

The static LeoCAD mesh checks report zero strict crossings for both vehicles. Centered radial tire clearance is 3.996 mm with a conservative 3.596 mm remaining after axial play. The separate seat inspection shows only the two known internal figure interfaces. The independent fixture rotates the front right shaft and adjacent bushes against both bearings in five-degree steps through 85 degrees. The remaining corners mirror it. Compare the unchanged shared shaft with its V2 fixture. Both flag 14 angles. All independent witnesses fall within the polygonal bore band allowing 0.01 LDU rounding. No positive running clearance, free rotation, clutch strength, loaded behavior or physical stability is proven.

## Construction and supply

Dynamic programming replaces runs of like-colored 2 by 2 bricks along the chassis with longer bricks within the same price evidence class. The grid audit preserves every original occupied cell and color, with four added bearing bricks for independent wheels. The solver rechecks support, connectivity and four roof contacts. This reduces seams and piece count without deleting internal volume. It does not simulate stiffness. Four side-facing 15068 curved elements soften the middle locker panels. V2's hood, bumper and fender silhouette remain. The wheel interfaces support 24, 26 and 28 stud chassis in tests. The complete service roof is still specific to 28.

US Pick a Brick snapshots dated 2026-12-28 cover only part of each model. The priced brick substitutions save $3.38. Four newly priced curved parts add $0.48 to recorded coverage while replacing unpriced tiles. Brown bricks and drivetrain changes lack comparable prices. No full savings, stock, live quantity or ordering claim follows. Supply sheets retain per-line evidence. History includes the 2026-12-30 [7L shaft](https://brickonomics.net/element/1301), [bearing](https://www.bricklink.com/v2/catalog/catalogitem.page?ccName=4211111&id=671&idColor=85) and [bush](https://www.bricklink.com/catalogItemIn.asp?P=3713&colorID=86&in=A) checks.

## Reproduce from V2

Use the configured Python and installed LeoCAD with the original V1, V2 and bearing studies present. From the project root run the following with the bundled Python variable from VEHICLE.md.

~~~powershell
& $python -B -c "import apc_v2 as a; a.build(True,None); a.build(True,False)"
& $python -B independent_probe.py
.\independent_probe.ps1
.\review_vehicle.ps1 -Study 665a37396bc928eb
.\review_vehicle.ps1 -Study 9b67ad4fc5570b25
& $python -B wheel_review.py
& $python -B -m unittest discover
~~~

The comparison and fixture scripts pin these two model revisions. Reassign the study identifiers and repeat exports if geometry changes.
