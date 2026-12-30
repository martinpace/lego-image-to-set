# Northern Faction APC V2

Open review.html after extraction. model.ldr includes the seat and the 30-piece roof. cabin.ldr and roof.ldr are separate inspections. Never combine their inventories with model.ldr. The four figure subassemblies are only in the cabin inspection. The screenshot establishes no visible occupant.

## Visual decisions

Keep the 18-stud wheelbase from V1. Compare both versions at 16 degrees elevation and 33 degrees azimuth. The additional 38-degree view approximates the source wheel-center line. This is a visual alignment, without a calibrated camera. The second version introduces twin low lamps under single upper lights, a forward-facing black tile under a visor, curved 11477 fender ends, vertical locker tiles on side studs, a raised bumper center and a more central roof station. The broad square bumper, bright brown deck and stepped central nose still differ from the weathered reference. The rear equipment, fixed station and seat layout are inferred.

## Assembly review

Build the floor around the bearing stations. Fit the long axles before the fenders. Slide the inboard bushes on from each end, leaving one LDU at each bearing. Fit the tire and rim together, then press the outer 3713 bush up to the hub. Check the four ends for rubbing. Preassemble the rear tubes and face panels before closing the shoulders. The CAD steps group inspections and do not prescribe a build sequence.

Lower the seat onto four exposed floor studs. The seated legs align at Z 288 with the chair centered at 300 LDU. The seat experiment tests 287 through 289 in half-unit increments for two leg designs. Only 73200b-f2 at 288 cleared. The open export finds no figure-to-vehicle crossings. The hips and headgear still have internal mesh flags. Roof clearance over the example figure is at least 11.9 mm. No driver sightline, controls or second occupant are established.

Lift the roof vertically. Long tiles and the circular base bridge two 8 by 6 plates. Four single studs grip the roof. Both modules are individually connected in the stud graph. Test repeated removal for loose rail plates. The 53 partially supported grid elements, light pods, side panels and cylinder mounts need handling checks. No strength or tip test has been performed.

## Motion

The additional outer bushes end at 157 LDU against a nominal shaft end at 159.5. Wheel retention assumes bush friction. The tire sweep leaves 3.996 mm centered and at least 3.596 mm after nominal end play. The unchanged 3700 and 50451 pair reuses the V1 bearing fixture. All crossing radii fall within the 16-sided bore facet band allowing 0.01 LDU reporting tolerance. The ideal shaft and bore both have radius 6 LDU. The polygon loses up to 0.046 mm radially. This explains a possible mesh artifact but establishes zero positive nominal margin. Rolling remains unresolved. No steering or suspension. No physical, price, stock or color verification.

## Reproduction

Use the existing V1 study and probe files described in VEHICLE.md. Run seat_probe.py, seat_probe.ps1, apc_v2.py, review_vehicle.ps1 -Study c35ebf5a034d0ec2 and vehicle_review.py build/vehicle/c35ebf5a034d0ec2 using the configured Python and LeoCAD. The service roof currently supports the 28-stud chassis only.
