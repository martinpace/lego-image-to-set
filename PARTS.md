# Phase 8 · Parts and construction intelligence

Open build/parts/index.html, or extract build/parts/phase8.zip and open index.html. Search the catalog by part number, shape, connection, evidence type or known element ID. Each model card links to the model, assembly draft, per-variant supply table and engineering report including the exact changes. The ZIP excludes source photographs and local mesh intermediates.

## Decision

Keep the Phase 7 originals available. The preferred digital review candidates are the 1,323-piece ranch and 317-piece clear coupe. The latter is a proposed visual tradeoff. The 315-piece coupe retains the original tint and wide lamp faces. None of these options has been selected by the owner, physically built or cleared for ordering.

| Draft | Pieces | Variants | Priced units | History alone | Unmatched |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ranch original | 1423 | 58 | 151 | 1272 | 0 |
| Ranch consolidated | 1323 | 58 | 151 | 1172 | 0 |
| Coupe original | 371 | 43 | 64 | 304 | 3 |
| Coupe consolidated | 315 | 43 | 76 | 236 | 3 |
| Coupe clear | 317 | 43 | 76 | 241 | 0 |

The ranch preserves its horse and terrain. The coupe retains its running gear and seats. Across like-for-like substitutions where every affected part has a snapshot price, the coupe saves $0.73. The ranch has no demonstrated price saving. The revised coupe priced subset totals $14.67 against $10.83 originally because it covers more of the build. Neither subtotal measures full cost. Historical manufacture does not establish a current US listing, stock, quantity, or exact mold for grouped aliases. No live shopping session was used.

## Data model

[The evidence registry](parts_engine.py) combines three US Pick a Brick price snapshots dated 2026-12-28, project history tables, specialized part records and [additional public catalog evidence](parts-history.csv) collected on 2026-12-30. The study produces 84 distinct LDraw files and 181 file/color variants. These are a local working set. Each file records nominal surface extents in LDraw units from the installed library. Upper and lower stud-grid roles are separate from protected axle, wheel, glazing, animal and saddle interfaces. Unclassified shapes remain fixed. Catalog records include available design and element identifiers, evidence dates, source references and explicit unknown live status. Negative listings and price conflicts cannot be used as affirmative offers.

For the separate coupe proposal, the catalog documents the [clear 7664 windscreen](https://www.bricklink.com/v2/catalog/catalogitem.page?ccName=6589819&id=262602&idColor=12) and [transparent 11477 slopes](https://www.toypro.com/us/product/57210/slope-2-x-1-curved/trans-clear). Each wide 15068 lamp becomes two 11477 halves. The fitter requires two supporting studs in the prior assembly. The windscreen changes from LDraw 40 to 47. Tint and the central lamp seams remain creative review items. The original clear 15068 and smoked 7664 were not confirmed in our working sources. A missing match is not proof of nonexistence.

## Construction and validation

The [brief](phase8.json) chooses retain, merge or propose for each direction. The same solver runs on both families. It enumerates level, same-color rectangles within each assembly group, keeping a whole source part intact until it can be replaced as a unit. A bit-mask search chooses disjoint combinations by evidence improvement, additional price coverage, comparable savings and part reduction, in that order. The solver rejects lost price coverage and known cost increases. Per-group search is bounded to the existing 16-piece chunks. It is not a global least-cost result. Replacing multiple pieces can change visible seams and flexibility.

Each regular fusion must preserve occupied grid coordinates, color, layer, interface class and the poses of all protected pieces. These checks establish nominal support compatibility. They do not measure clutch strength or enforce every possible submodule split within a group. Separate assembly groups remain separate. The solver never crosses the ranch horse module or coupe roof boundary. Before building, check seam changes, lifting points and access by hand.

[LeoCAD and MeshReview](parts_mesh.ps1) regenerate mesh evidence for changed placements, including a separate occupied car. All three unoccupied revisions show zero strict crossings. The two occupied variants show only the known internal figure contacts. All preserve the model bounds and the projected bottom rectangles at one LDU resolution. This comparison is a stability proxy, not a center-of-gravity test. Tire sweep clearance remains at least 1.52 mm after nominal play. The top-down screen retains 18 axle-group warnings requiring lateral insertion. Free rolling and friction retention remain unresolved. The staged PDFs are review drafts and do not guarantee assembly order.

The Phase 7 dashboard remains unchanged. Phase 8 reuses its renderer, dependency checks, inventory reconciliation and PDF generator. Additional evidence, change logs and mesh hashes enter the revision identity. The comparison includes three dry-run controls. The barracks, refinery and APC yielded 20, 30 and 42 potential merges respectively. They have no new published CAD or fresh collision claims.

## Reproduction

Use the existing prerequisites in [UNIFIED.md](UNIFIED.md) plus the original control model folders under output/barracks-3ps, output/refinery-v3p and build/vehicle/665a37396bc928eb. The mesh and render caches assume the same installed versions. Rebuild under fresh cache paths when changing tools or library.

~~~powershell
$python=Join-Path (Split-Path (Split-Path (Split-Path (Get-Command node).Source))) 'python\python.exe'
& $python -B pipeline.py parts --source phase8.json
& $python -B -m unittest discover
~~~

Use build/parts/study.json for the complete revision list and controls. All strategy outputs remain pending review. The next creative phase should compare visual consequences of edits and evaluate candidates against explicit owner preferences.
