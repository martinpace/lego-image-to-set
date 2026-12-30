# Coastal coupe · Cross-vehicle benchmark

Start with review.html and model.ldr. The inventory covers the empty car, including both seats. The fit, cabin, roof and running gear files are inspection views. They repeat model parts. The local review embeds the owner's reference. The ZIP review excludes the photograph.

## Transfer from the APC

The APC and coupe use the same contrast-based wheel fitting, stud occupancy and connectivity checks, connector frames, bearing alignment, cylinder clearance, seated pose, LeoCAD exporter, mesh analysis and inventory reconciliation. Vehicle recognition now accepts different overhangs, projection factors and wheelbase candidates. The coupe adds a road-wheel fit fixture, a through-axle length screen, a low body generator and paired seat wells. The APC's eight-stud tires, armored body and cabin layout do not carry over. The new shape still needs an assisted body-family choice, landmark annotations and authored construction rules.

The supplied photograph is 600 by 973 pixels. An assistant located the body, tires, inlet, lamps, windscreen and paint samples. Exclude the ocean, cliffs, pavement and shadow. Contrast refinement found wheel centers near (371,484) and (543,391), with apparent diameters 112 and 106 pixels. Their separation is 1.79 mean tire diameters. Assuming a 0.54 projected fraction gives a 15.3-stud wheelbase with the selected tire. This is a design assumption from one view. At 0.50 the estimate becomes 16.5 studs and at 0.60 it becomes 13.8. Median sampled paint selects orange from a five-color approximation. No logo or make is inferred.

| Stud length | Wheelbase | Evaluation |
| --- | --- | --- |
| 28 | 14 | Reject for the ten-stud cabin requirement |
| 30 | 16 | Best proportional match, full CAD export |
| 32 | 18 | Grid, bearing, seat-envelope and sweep tests only |

The body is 14 studs wide, 16 across the mirrors. Approximate outside dimensions are 24 by 12.8 by 8 cm. The low hood, bright lamps, inset black accents, glazed canopy and dark side openings interpret the image. The roof, square wheel openings and nose are angular. Rear lights, hidden side and two seats are inferred. No occupants are clearly visible. A first render exposed inward-facing spokes and a truncated roof. The final revision faces the spokes out, spans the windscreen, rounds the nose, fills the roof depression and reduces the side stripe.

## Mechanics and assembly

All four combinations of rims 56145 and 54087 with tires 55978 and 44309 passed the isolated static pair test. Tire 44309 exceeds the available 50 LDU arch radius by 4 LDU. Select dual-spoke 56145 with 55978 at radius 46.18. Two 3708 shafts pass through paired 3700 bearings. Six shaft lengths were compared against a 20 LDU hub with a project screening threshold of 90 percent engagement. Each hub engages 18.5 LDU. Two 3713 bushes per side space the rim from the bearing, leaving 1 LDU of nominal lateral play. Rim retention depends on friction. Install the bare shafts before wheels, then slide on spacers and preassembled wheels from outside.

The conservative tire sweep retains 1.53 mm clearance after nominal play. Floor clearance is 9.67 mm. The paired bearing fixture still flags 14 of 18 angles in a quarter turn. Witnesses remain in the faceted bore band with 0.01 LDU reporting tolerance. Free rotation, axial retention, steering and physical durability are unproven. The stud graph treats curved footprints conservatively as full rectangles and can overestimate clutch. Inspect the 30 partial supports, especially the two single-contact nose corners and cantilevered wheel decks. The CAD layers are inspection groups, not assembly instructions.

Insert both seated figures before the windscreen and roof. The 7664 screen sits on the front ledge. The cap spans its top studs and the rear bulkhead. Check alignment and attachment by hand before applying pressure. The open and closed fit meshes show no figure-to-car or inter-figure crossings. Existing internal hip and headgear flags persist in each fit figure. The unoccupied car has zero strict mesh crossings. No physical fit or independent strength proof is implied.

## Supply and reproduction

US snapshots dated 2026-12-28 price 64 pieces. Another 18 have history alone and 289 are unmatched. In particular verify the glazing, clear curved lamps, orange panels, rims and tires before pursuing an order. No complete price, live availability or element mapping is established.

Use the configured Python variable from VEHICLE.md and the installed LeoCAD. Run from the workspace.

~~~powershell
& $python -B road_probe.py
.\road_probe.ps1
& $python -B coupe.py "$HOME/Downloads/sportscar_example.webp"
.\review_vehicle.ps1 -Study 50c086181405474c
& $python -B coupe_review.py build/vehicle/50c086181405474c "$HOME/Downloads/sportscar_example.webp"
& $python -B -m unittest discover
~~~
