# Phase 9 · Creative concept review

Open [the local comparison](build/concepts/index.html). Select a card, move the opacity slider and show the reference guides. The studio image shows the LeoCAD model. The overlay uses its projected triangles. The [portable edition](build/concepts/phase9.zip) includes six CAD files, images, scores, inventories and audits without the private photos. Extract before opening index.html.

## Findings

Lower loss indicates closer agreement with this reference under the chosen weights. Compare within a family only. Differences measure changes in a heuristic, with no established threshold for human preference.

|Direction|Pieces|Mean loss|Design decision|
|---|---:|---:|---|
|Coastal|317|0.30312|Clear Phase 8 baseline|
|Slipstream|308|0.28944|Keep broad nose, sweep lamps, lower roof one plate and move inlets two studs rearward|
|Club|308|0.30558|Explore a tapered nose and high contrast detailing|
|Homestead|1,323|0.38179|Compact Phase 8 baseline|
|Lamplight|1,324|0.37310|Lighten posts and raise lantern by one brick|
|Open yard|1,323|0.38895|Move barrels and horse apart to open the porch view|

Slipstream reduces mean loss 4.5% and beats Coastal in three views. At the fitted view the inlet box overlap increases from 0.087 to 0.294. The windshield still looks too narrow, and the lamps read as stripes. The blocky nose remains a compromise. Lamplight improves 2.3% and wins two views. At focal length 1500 the baseline wins 0.37413 to 0.37500. The wagon wheel has zero box overlap and the stairs and barrels remain poorly aligned. The gable is cropped in the source.

## Experiment

Run `python pipeline.py creative` from the workspace with the existing project Python, LeoCAD library and PowerShell setup, both original Downloads files, Phase 7 vehicle study and Phase 8 seed revisions present. See [concepts.py](concepts.py) for exact input pins. Use `python creative_review.py` to rebuild the review from scored and audited outputs. Run `python -m unittest test_creative` after generation.

1. Generate 16 body variants and eight layouts. Preserve the car rolling assembly and cabin constraints, reuse packing and glazing rules, and translate existing ranch modules rigidly. Check baseline equality against both seeds. The search space and semantic part rules are family-specific.
2. Render all variants with the same three cameras per family. Fit perspective to eight hand-selected anchors once for the car (about 11.5 px RMS per coordinate), then vary yaw by four degrees either way. [Car annotations](coupe-fidelity.json) assign 42% to silhouette overlap loss, 32% to six landmark box losses, 16% to orange palette mismatch and 10% to visible part boundaries per foreground pixel. The latter includes intentional joints. Transparent glass is opaque in the depth pass. Exclude the low black chassis plate from inlet tagging.
3. Reuse [ranch annotations](ranch-fidelity.json) at focal lengths 1900, 1500 and 2600. Roof profile, architecture, props and colors carry weights 2, 3, 2 and 1. Seam density is diagnostic. Neither study reconstructs unseen sides from the photo.
4. Take the lowest mean with full initial historical coverage in each family. Test three mirror and intake combinations and seven lantern, horse depth and barrel combinations. Preserve parent hashes and individual view results in [first pass](build/concepts/search.json) and [refinement](build/concepts/refined.json). The two extra camera settings test sensitivity on one image, not independent observations.
5. Retain baseline, leader and a deliberate contrast for each family. Only these six receive the final mesh, access, supply and LeoCAD inventory checks. All six reconcile and show zero unexpected static crossings. The occupied coupe check distinguishes known internal figure intersections. Each coupe has 18 vertical access flags requiring axle and assembly review. Zero ranch flags does not prove stability. Generator contact figures describe the pre-packing structure. Repeat support, motion, pose and sequence checks on any selected production revision.

Historical color evidence covers the shortlist after adding [black 50950 catalog evidence](https://www.bricklink.com/catalogItemIn.asp?P=50950&catID=817&colorID=11&in=A&ov=Y&srt=0&srtAsc=A&v=0) for Club during final audit. Search-stage unknown counts preserve the earlier evidence state. Only 76 of 308 Slipstream pieces and 151 of 1,324 Lamplight pieces have price evidence. Stock, full cost and physical performance remain unknown.

## Review boundary

The initial highlights express recommendations. Each optional local JSON record contains a model SHA-256, advance or revise preference and written evidence. Validate a saved record with `python pipeline.py creative --policy PATH`. The check rejects unlisted revisions and invalid choices. It checks format and identity only. It cannot authenticate authorship or promote a model. No creative selection has been recorded. No production instructions, purchasing requests or external transfers were made.
