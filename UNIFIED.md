# Phase 7 · Unified design review

Open build/unified/index.html or extract build/unified/phase7.zip and open index.html. All four directions are review drafts. No selection or purchasing authority is implied. The ZIP excludes private reference images and raw decision notes.

## Running the integration

The supplied phase7.json is an executable project brief. From this workspace, use the configured runtime, the approved local LeoCAD installation, both original references in Downloads, and the existing [mechanics](MECHANICS.md) and [road](COUPE.md) study outputs. The framework uses their mesh evidence and rejects a different source image, placement change or damaged export. It relies on the existing local parts snapshots.

~~~powershell
$python=Join-Path (Split-Path (Split-Path (Split-Path (Get-Command node).Source))) 'python\python.exe'
& $python -B pipeline.py unified --source phase7.json
& $python -B -m unittest discover
~~~

One command reads the brief, resolves the source studies, evaluates alternative scopes or paint schemes, exports CAD images and parts, checks assembly groups, evaluates supply coverage, creates illustrated PDF drafts and publishes the comparison. A second run checks sealed outputs before reuse. If a hash fails, investigate the changed input. Regenerate the affected cache under a new version when intentionally changing camera settings, the installed renderer or the parts library. The cache verifies file integrity but does not detect installed tool upgrades.

## Brief and review rules

Each project names a family, reference, requirements and one or more directions. The first direction is the comparison baseline. The family adapters currently support the ranch with or without its removable horse module and the coupe with sampled or red paint. These controlled changes test the system. The ranch horse requirement was chosen to exercise rejection. The red alternative is an illustrative departure from the photograph. No owner budget or piece cap was assumed.

Required subject labels are matched against adapter output. Positive integer max_pieces and max_usd are optional. The latter represents a parts-only budget in whole US dollars. A priced subset over budget fails. Otherwise cost compliance stays unresolved without a complete current quote. Designs outside the brief remain visible for comparison.

After an explicit creative decision, pass --policy with a local JSON document keyed by project ID. For each reviewed project supply revision (the full 64-character ID from portfolio.json), choice (advance or revise) and evidence (the owner's actual decision). The file is a manual record, not authentication. A decision applies only to that revision. An older record is marked stale. Only an advance within the brief can appear in the shortlist. No setting enables purchase, upload, final release or physical certification. The benchmark run supplied no decisions.

## Evidence and outputs

| Direction | Pieces | Variants | CAD groups | PDF pages | Priced units | History only | Unmatched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Full ranch | 1423 | 58 | 127 | 128 | 151 | 1240 | 32 |
| Porch without horse module | 1412 | 53 | 126 | 127 | 151 | 1239 | 22 |
| Sampled orange coupe | 371 | 43 | 30 | 31 | 64 | 18 | 289 |
| Red coupe | 371 | 43 | 30 | 31 | 41 | 18 | 312 |

The rack of parts for each group comes from the staged LDraw model. The ranch adapter imports the latest engineered scene and can omit its final 11-piece horse and terrain module. The coupe adapter rebuilds the 30-stud car. Repainting changes 215 units across groups 4–24. The inventory diff counts each recolor as one removal and one addition. Coverage uses dated local sources. No partial price comparison establishes total savings. Supply files are evidence sheets, unsuitable for ordering.

The revision key covers the requirements, option, reference and observation hashes, original geometry evidence, staged CAD file, CAD export hashes, supply tables and workflow code. Each revision includes the model, rendering, LeoCAD inventory, sourcing evidence, assembly log, check report, PDF and checksum manifest. portfolio.json holds the decisions' digest and comparison results. Revisions persist independently of the current dashboard.

## Limits

The original static crossing result is inherited only for an identical ordered list of part files and transforms or an exact retained prefix. Color is excluded from this geometric comparison. All four inventories were independently exported from LeoCAD. A new arrangement requires new mesh evidence. A disconnected subset could still clear a static test. Only the defined removable module is supported here.

The illustrated drafts preserve CAD group order and subdivide groups above 16 pieces. Cyan outlines show additions. All placements are numbered from one in the access report. The vertical approach screen tests earlier bounding boxes wholly above a new box with horizontal overlap. It reports no ranch warnings and nine in each coupe wheel group, 26 and 27. Follow the lateral shaft note there. This screen can miss intersecting boxes, hidden parts and handling conflicts. Loose modules, visibility, clutch, assembly order, vehicle rolling and physical stability still need review. This is not a validated build sequence.

The next priority is a shared assembly representation that can support arbitrary subject substitutions, automatic revalidation and evidence-aware component selection. The current adapters depend on two specific studies and assisted interpretation.
