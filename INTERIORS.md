# Interior cost studies

Open changes.html for the changed courses. Each plan faces the same way as the source model. Inspect model.ldr in LeoCAD. This is a separate candidate. The V3P booklet and ordering draft still describe the original V3P.

## Decision

Keep V3P as the preferred build. Five edits reduce the estimated parts subtotal by $0.71 (0.38%) at the cost of an extra part, an extra part/color combination and less lateral tying near the crown. The study is useful for evaluating the optimizer. No physical testing establishes equivalent stiffness.

| Measure | V3P | Candidate |
|---|---:|---:|
| Estimated parts, US snapshot 2026-12-28 | $186.28 | $185.57 |
| Pieces | 1,262 | 1,263 |
| Part/color combinations | 30 | 31 |
| Partially supported placements | 46 | 46 |
| Missing bearing studs | 248 | 242 |
| Longest bridge | 4 | 4 |
| Main chassis first connected | 10 | 10 |
| Detailed steps | 147 | 147 |

The search recognized 91 enclosed placements, 597 exposed placements and 574 protected placements. It evaluated 1,018 eligible moves. Steps 8 and 9 remove one 2 × 2 brick and shorten a 2 × 6 to a 2 × 4. Step 17 shortens a 2 × 8 to a 2 × 3. Step 139 replaces two 2 × 8 braces with four 2 × 2 posts. The crossing pair above remains. In particular, check local flex in the shortened footing and lateral movement of the posts before considering a physical release.

All six separator subassemblies match the originals. The installation model stays connected from step 10 through step 97. The detailed sequence includes loose pod builds through step 116. The CAD audit found 1,659 matching interfaces, zero strict mesh crossings and zero flagged non-mating insertion paths. Front, reverse and overhead silhouettes match exactly. RGB values differed at 313, 172 and 6 pixels respectively. No view exceeded 0.017% changed pixels. The views sample the exterior and cannot certify every viewing angle.

The second benchmark, Barracks 3PS, identified 128 enclosed parts. No move passed within 2,000 attempts. The result is byte-identical to the input at $231.79. Its existing five-stud bridge ceiling was retained.

## Method and scope

1. Flood exterior air from a padded bounding box on a one-stud by one-stud by one-plate grid, including the underside and openings. Known opaque rectangular solids, including closed ribbed and side-stud wall bodies, stop the flood. Other parts, unknown colors, glazing and fittings remain protected and do not block the flood. Enclosed means inaccessible to that flood. Sealed interiors can include intentional details. Use locked steps to protect them.
2. Consider standard bricks wholly inside the shell. Test removal, shortening, two end supports or joining adjacent bricks in the same step. Replacements retain color, height and step, occupy a subset of the old cells and require selectable listings. Reject missing source prices. This is a bounded greedy search with joins and end supports first, then higher savings and later steps. It makes no global optimality claim.
3. Reject any increase in the five measures recorded as before and after in study.json. In order these are partial placements, missing studs, longest bridge, maximum overhang and longest entirely unsupported row or column. The bridge policy also caps the source. Staggered short posts cannot exceed three consecutive courses or the source run at that stud, whichever is greater. Validate support, collision, insertion, fittings and connectivity in order. Every prefix must have no more disconnected groups than the source. Individual load paths can change.
4. Recheck the opaque exterior set, canonical model and full price delta. The separate review command requires independent LeoCAD exports and the existing mesh scanner. It compares every supplied reference view, requiring identical alpha masks and at most 0.1% differing pixels per view. Use identical cameras. The supplied review adapter supports the project's CAD material palette and uses the V3P module checks for the refinery-v3p source folder.

Prices are dated candidate estimates excluding fees, tax and shipping. Availability at required quantities and exact fin mold revision remain unverified. No uploads, purchase or new service access are needed.

## Reproduction from the repository root

Use the existing Python installation. Provide canonical flat LDraw and classified US listings in the supports.py schema. Optional JSON fields are budget (1–5000 trials, default 350), bridge (default 4 studs) and locked (one-based step numbers). Baseline prices must cover the whole model. Files are written under build/supports using the printed study ID.

    python3.14.exe -B -S pipeline.py local --interior --source output/refinery-v3p/model.ldr --snapshot barracks-us-20261228.csv --supplement refinery-v3p-us-20261228.csv --policy interior-study.json
    python3.14.exe -B -S pipeline.py local --interior --source output/barracks-3ps/model.ldr --snapshot barracks-us-20261228.csv --policy interior-hall.json

For the refinery benchmark use the approved LeoCAD installation and project Python runtime with Pillow.

    ./review_cad.ps1 -Study c383bea74db7f223 -RadialViews
    ./review_mesh.ps1 -Study c383bea74db7f223
    $runtime = Split-Path (Split-Path (Split-Path (Get-Command node).Source))
    $python = Join-Path $runtime 'python/python.exe'
    & $python -B interior_review.py build/supports/c383bea74db7f223 output/refinery-v3p
    python3.14.exe -B -S -m unittest

The archive excludes the large intermediate OBJ and scanner tables. Regenerate them for a fresh review.
