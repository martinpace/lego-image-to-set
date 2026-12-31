# Phase 18 · Utility truck

[Studio view](build/composition/aeba6d644103c1a7/hero.png) · [CAD](build/composition/aeba6d644103c1a7/model.ldr) · [Assembly review](build/composition/aeba6d644103c1a7/assembly.pdf) · [Draft package](build/composition/aeba6d644103c1a7/draft.zip)

The [Phase 17](PHASE17.md) rejection is now a development case. This run measures response to assisted observations. Independent transfer needs another unseen image.

## Selection and scale

[The brief](truck18.json) supplies width, deck height, cabin height, paint and required details. [Local annotations](truck18-scene.json) identify visible features and bound the two near wheels. Automatic selection counts compatible labels and rejects ties or missing evidence. Open, roofed, low carrier and tall utility bodies have separate wheel diameter and axle spacing candidates. The carrier still uses its dedicated APC builder. Road cars retain their own calibration.

For the truck, wheel aspect gives an approximate projection factor of 0.73. Correcting the measured spacing of 1.52 wheel diameters gives about 2.08 diameters. With eight-stud wheels the closest supported spacing is 16 studs. This assumes circular tires and approximately common image scale. The 26 by 14 stud body faces right. Deck height changes the body relative to the axle. It does not increase tire radius.

The vehicle can stand alone. Its modular shell has a short hood, split glazing, three side bays, grille, bumper, raised roof equipment, three lamps, two antennas, mirrors and door handles. The far side is mirrored by assumption. The rectangular arches and trim simplify the tapered body. Handles are fixed and the curved roof cable is omitted.

## Evidence

[Nine sensitivity runs](build/composition/truck18-sensitivity.json) each removed one observation and relaxed its requirement. Every run changed the placement multiset. Restoring the requirement rejected each incomplete input. Counts include relocated parts on both sides of the comparison.

| Removed observation | Removed placements | Added placements |
|---|---:|---:|
| Short hood |153|157|
| Side windows |30|60|
| Split windshield |3|3|
| Grille and bumper |16|10|
| Roof module |29|0|
| Roof lamps |9|0|
| Antennas |4|0|
| Mirrors |6|2|
| Door handles |12|4|

GT Grid (419) and Roadside (282) reproduced byte-identical CAD with original and automatic selection. APC V2 (626) matched through its original builder. A separate GT control accepted zero drivers. Only the primary truck received full engineering review in this comparison.

The [report](build/composition/aeba6d644103c1a7/report.json) covers 485 placements, 40 variants and 63 assembly groups. The connected shell has 22 single contacts and 77 partial supports. Static screening and 481 insertion moves showed no intersections. Both deliberately blocked controls triggered. Rotation flagged 64 shaft and bearing pair-angle samples. Check the axle fit, retention, roof support and build sequence physically before release. Free rolling and stability are unverified.

[Supply evidence](build/composition/aeba6d644103c1a7/supply.csv) covers 73 pieces with snapshot prices totaling $17.43, 51 with historical evidence only and 361 without positive coverage. Total cost and current availability are unknown. No order or upload.

## Local replay

Keep the original reference in Downloads and the prior regression outputs in build. Use the existing project environment.

```powershell
python pipeline.py compose --source truck18.json
python sensitivity18.py
python -m unittest test_synthesis
```
