# Phase 14 · Roadside

[Model and evidence](build/composition/7b3d731bd659af7c/draft.zip) · [Instruction review](build/composition/7b3d731bd659af7c/assembly.pdf) · [Source brief](friends14.json)

## Result

The failed Phase 13 case now generates one vehicle and four figures in the same CAD scene. This was a development regression using the known image. The compiler required new code and a richer brief. No independent generalization score is claimed.

Run python pipeline.py compose --source friends14.json with the original Downloads photograph and the existing local toolchain. The compiler checks its exact hash and size against friends13.json. The prior 189 frozen files are preserved in build/phase13/frozen-sources.zip and match phase13-freeze.json. The historical harness intentionally rejects modified working sources.

## Supported design space

The new compose branch accepts one open vehicle in side profile and front-facing adult figures. The operator supplies wheel regions labeled front and rear, body paint, projection, subject boxes, minifigure colors and intended poses. The legacy oblique recognizer remains separate. Wheel fits on the original photo give a spacing of 4.30 diameters and select a 20-stud wheelbase. The 30 by 14 stud vehicle has five-stud overhangs and four wheels. Both hidden wheels and the interior are inferred. The background is omitted. Pavement is the assumed display surface, not an included base.

Calibration uses the wheel centers and selected wheelbase. The ordinary gathering adapter now accepts explicit basis and placement plans with frame-width fallback. The side recipe supports even wheelbases from 16 to 28 studs with a limited fit tolerance. The structure test covers all seven lengths. Full CAD and motion evidence applies to this revision alone.

The planner preserves left-to-right order and minimizes squared displacement from projected torso centers on a four-LDU grid. It reserves at least 64 LDU between neighboring figures. Smooth tiles support bent legs on the near sill. The flanking figures tilt eight degrees toward the side. Foot and body extrema set the ground height and nominal side plane. These are loose display arrangements. The closest point can be headwear, and contact or static balance is not proven. Unsupported pose or support requests fail explicitly. The figures do not link arms, and sunglasses, hanging camera, raised knee, crossed ankles and the waterfront are omitted. The body simplifies the long curved fenders and chrome trim.

## Engineering hold

The 248-piece hull has one connected stud graph. Eighteen running-gear pieces and sixteen figure assemblies bring the inventory to 282 across 39 variants. The 37 groups reconcile to the LeoCAD inventory and supply CSV. The 38-page PDF shows the nose below in the plan inset and toward the right in the studio render.

Five static pairs are internal to figures. Eight individual insertion flags occur inside figures. Four additional preassembled figure sweeps found no crossings. Two intentionally blocked vertical shaft paths were detected. Rotation testing at 15-degree increments detected 64 shaft/bearing pair samples. No external rotation conflicts were detected. These are discrete mesh checks with simplified interfaces. Do not infer free rolling or secure fit. Brace the figures and immobilize the car during review.

The local records cover 87 pieces with dated prices and 99 with historical evidence only. The remaining 96 lack positive coverage. Stock and total cost remain unknown. No order, creative acceptance, physical validation or production release.
