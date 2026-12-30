# Vehicle engineering · Northern Faction APC

For the second family and photographic transfer results see [Coastal coupe](COUPE.md).

[Wheel systems and construction optimization](WHEELS.md) compares two optimized chassis using V2 as the benchmark.

See [V2 engineering review](APC_V2.md) for the current revision. The following baseline is retained for comparison.

Extract study.zip and open review.html. Use model.ldr for the 571-piece display study. The alternative chassis files are mutually exclusive. The cabin image contains a clearance gauge excluded from the inventory. The original image is only embedded in the local reference.html.

## Interpretation and proportions

The owner supplied the vehicle identity. An assistant annotated the near-side tires, sloped nose, visor, roof station, storage and rear cylinders. A local contrast search adjusts each approximate ellipse center and size. It looks for dark tire edges on lighter surfaces. Unsupported wheel counts and weak boundaries require review. This method needs initial regions and cannot independently recognize arbitrary vehicles. Road markings and buildings are excluded. No person is clearly visible.

The near-side tires measure about 166 and 135 pixels vertically. Assume equal sizes, two mirrored wheels, straight axles and a front at the lower left. The screen separation divided by mean diameter is 1.80. A provisional 1.25 foreshortening factor gives a target of 2.26 tire diameters. This single view does not establish true length. The simpler rectangle estimate favored a 16-stud wheelbase. The refined ellipse estimate favors 18.

| Main chassis | Wheelbase | Pieces | Variants |
| --- | --- | ---: | ---: |
| 24 | 14 | 483 | 46 |
| 26 | 16 | 529 | 47 |
| 28 | 18 | 571 | 48 |

All lengths use the same four-stud bumper extension. The selected envelope is approximately 16 × 32 studs. The brown and gray armor, lamps, grille, slit and fixed circular roof detail interpret the screenshot. The visible rear cylinders are simplified. The hidden rear, interior and symmetry are inferred. The template supports this family of four-wheel carriers. It does not infer a drivetrain, steering, suspension, working weapons or accurate passenger capacity.

## Construction and mechanics

[Vehicle generation](vehicle.py) layers skin plates, two bearing stations, a hollow central well, side boxes, overlapping shoulder decks and a roof. The stud graph checks nominal support and final hull connectivity independently of the mounted accessories and wheels. The 28-stud hull has 58 partial bearings. Long fender overhangs, the bumper, wheel retention and side tubes need handling tests. The CAD steps are inspection groups. In a build, preassemble the rear cylinders on their side-stud bricks before fitting those bricks. Position the seating gauge before roof closure. The seated envelope fits with about 13 mm overhead and 7 mm total lateral clearance. It floats slightly over the floor to test space only.

Four Technic 3700 bearings align with two 50451 axles. Each side has a 3713 bush and a 32123 half bush. The nominal 1 LDU gap per side leaves about 0.4 mm axial movement to each stop. Friction on the keyed rim is assumed. The swept tire cylinders clear the body boxes by at least 6.9 LDU (about 2.8 mm) when centered. Moving laterally by the nominal play cannot consume that entire gap. The tread radius comes from the installed mesh. No ground obstacle, load or deformation is simulated.

Five rim and tire pairs were compared in this order. The numbers count strict triangle crossings in the CAD representation.

| Rim | Tire | Crossings |
| --- | --- | ---: |
| 56145 | 55976 | 291 |
| 56145 | 61481 | 288 |
| 56145 | 44309 | 0 |
| 4266 | 2857 | 0 |
| 4266 | 4267 | 0 |

The last pair preserves the large treaded silhouette. The selected revision passed static mesh and independent LeoCAD inventory checks. At 14 of 18 sampled angles in one 90-degree axle symmetry interval the bearing surfaces flagged. All witnesses lie in the nominal cylindrical contact band. As in [the connector study](MECHANICS.md), this leaves free rotation unresolved. No physical verification, current US price, stock, full color history or ordering manifest is claimed.

## Reproduction

Use the existing bundled Python and installed LeoCAD. Replace the study ID with the printed directory if inputs change.

```powershell
$python=Join-Path (Split-Path (Split-Path (Split-Path (Get-Command node).Source))) 'python\python.exe'; & $python -B pipeline.py vehicle --source "$HOME/Downloads/empiresmod_northernfaction_apc.jpg" --view apc-scene.json
& $python -B vehicle_probes.py
.\vehicle_probes.ps1
.\review_vehicle.ps1 -Study b588380abcb8d304
& $python -B vehicle_review.py build/vehicle/b588380abcb8d304
```

The [annotated evidence](apc-scene.json) is tied to the original image digest. The contact probes are diagnostic fixtures and must never be added to the vehicle inventory.
