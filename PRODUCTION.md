# Phase 10 · Provisional assembly review

Open index.html in the extracted package. Both designs remain on mechanical hold. No order authorization or creative selection is implied. The PDFs show the prescribed positions for engineering review. Stop at a fit conflict and never force a connection.

|Draft|Pieces|Variants|Groups|Sampled moves|US snapshot coverage|Partial subtotal|
|---|---:|---:|---:|---:|---:|---:|
|Slipstream|308|43|38|304|76|$14.67|
|Lamplight|1,324|58|135|1,324|151|$53.47|

These are dated price fragments. Remaining quantities have historical evidence only. No live stock, total estimate, tax, shipping, purchase or upload. Test occupants are excluded.

## Reading the evidence

Each model.ldr keeps the exact ordered placements, colors and orientations of the pinned Phase 9 source. Only instruction boundaries change. The assembly log uses one-based groups and zero-based inclusive placement indexes. CAD exports supply the images and parts.csv. The PDF plan shows bounding rectangles, with the new parts in teal. Y points down in LDraw. In the exported mesh and sweep data the axes are LDraw X, Z and negative Y. The plan places the front below, with positive X right on the coupe and left on the ranch.

Each sweep.csv row lists the first placement index, moving part count, outward unit direction in three mesh axes and clearance distance in LDraw units. Approach from that offset toward zero. Treat each tire and rim as a prefitted unit. Their internal installation and finger or tool access are untested. The final two coupe rows are deliberately blocked top-down shaft controls. sweep-paths.csv gives the first detected offset for each pair when scanning outward at one-unit intervals. Zero uses the static mesh check. Strict triangle crossings with a 0.05-unit tolerance can miss grazing, containment and between-sample contacts.

## Mechanical holds

Slipstream has 18 legacy vertical flags. Insert each shaft from positive X through both bearing holes, then add paired bushes and wheel units from their respective sides. Both blocked controls detect interference. The proposed paths have no sampled crossings. Shaft and bearing surfaces intersect at some rotation samples. Check radial clearance and axle play before treating this as a rolling model.

Lamplight uses side entry for the door hardware and both horns. The wagon wheel and pin axes align but the hub crosses the pin at a two-unit offset. At group 127 stop for retention and fit review. Later pages document the proposed layout. Keep the barrel, lantern and horse bases separate. The horse supports, spacer and saddle require physical checks.

The rotation test uses the final scene, turning each nine-piece axle set and the wagon wheel separately from 15 through 345 degrees in 15-degree increments. sweep-turns.csv records intersecting pairs per angle. The only detections involve shaft/bearing and hub/pin pairs. A crossing can reflect simplified connector geometry. Neither free rolling nor compliant snap fit is established.

support.json lists possible earlier contacts by bounding box, ground parts and loose candidates. The level work surface supports loose starting pieces. No elevated placement lacked a possible neighbor. This is a coarse screen and cannot establish stud engagement, center of mass, stability or strength.

## Reproduction

Run python pipeline.py production with the existing configured workspace, source concepts and LeoCAD. Optionally supply --policy REVIEW.json for a Phase 9 feedback record. Only matching source hashes are accepted. This records preference status only and never releases a revision. Run python -m unittest test_production for targeted checks. Model, instructions, inventory, supply and evidence hashes are in report.json. The source hash identifies the design, the model hash identifies the sequence, and the revision binds workflow and evidence. Use a fresh build after any source change.
