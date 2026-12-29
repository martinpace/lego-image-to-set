# Roof deck search | Brenodi studies

Use the revised **03PS** for the next design review. Both candidates use 1,053 pieces and the same 48 procurement lines. The 03PS revision keeps the backing under every transparent tile and uses 110 steps. The original booklet still belongs to the original 03PS only. Study folders contain candidates, not their source models.

| Main deck metric | 03P | Revised 03P | 03PS | Revised 03PS |
|---|---:|---:|---:|---:|
| Deck plates | 24 | 9 | 10 | 9 |
| Interior seam length, studs | 244 | 92 | 100 | 92 |
| Untied length, studs | 158 | 22 | 38 | 24 |
| Four-way intersections | 11 | 0 | 2 | 0 |
| Longest unsupported transverse run | 7 | 3 | 3 | 3 |
| Partial bearings, whole model | 31 | 16 | 17 | 16 |
| Assembly steps | 107 | 120 | 107 | 110 |
| Estimated US parts | $205.47 | $231.62 | $231.79 | $231.62 |

See decks.svg for the plate boundaries and actual support positions. Both designs place pairs of light gray 6 × 12 plates along the sides. The center uses three dark gray 4 × 8 plates and two 6 × 8 plates. The middle strip spans both side joints at the halfway point. Compared with 03P the backing changes beneath 108 transparent stud positions. The 03P search adds two walls for $23.70 and spends another $2.45 on the deck. The 03PS search retains the existing walls and saves $0.17. Prices are from the December 28, 2026 US snapshot, excluding fees, tax and shipping. No quantity check or upload.

## Search and assembly

Use the standard support CLI with a nested deck policy. Coordinates and wall limits follow SUPPORTS.md. The deck must be a rectangle containing only complete standard studded plates. The search considers up to two additional walls, up to 32 studs across, and at most 64 wall layouts reaching the target. It retains existing walls when the target is already met. Only listed plate and color combinations qualify. The original deck must be priced for a net comparison.

The search tiles strips along the walls, requiring continuous support at the edges of each strip. It retains the best strip suffixes and a bounded set of partial combinations per width. For each shape it favors matching the original backing under color 43, then lower price and fewer other color changes. mirror_glass enforces paired left/right backing colors where both positions have glazing. max_recolored_glass counts stud positions. The wall budget and net_limit are separate, in cents. These policies allow $25 for supports and $28 total increase. Set a negative net limit to require savings.

An interior seam unit is one stud of shared boundary between two plates. Count it as tied when the same stud-bearing part immediately below, or the same structural plate immediately above, spans both cells. Tiles do not count as structural ties. A four-way intersection occurs where four plates meet. The ranking adds wall and new deck cents, 10 points per untied unit, 100 per four-way joint, 4 per plate and 2 per changed glazing position. These are design preferences. The search is bounded and does not prove optimality or strength. It excludes layouts with more untied length than the original. Roof-only proposals must improve untied length, then price, then count in lexicographic order.

Each added course is tried alongside the original matching height before closing the roof. A second schedule places the walls immediately before the deck. For new wall and deck pieces a two-stud horizontal margin around the footprint must be clear of earlier bodies projecting above the installed top. This conservative proxy flagged 36 late wall placements in the 03P study and none after interleaving. See changed_steps in study.json for the resulting sequence. It does not model fingers, stud tips, exact grip, force or tool reach. Normal connection, pose, collision and path checks apply to the entire model. The independent LeoCAD mesh reviews detected no strict surface crossings or non-mating insertion obstructions. Two original flush bracket interfaces remain. Check hand access, clip fit, roof flex and lintel seating in a future physical trial.

## Reproduce locally

Run in the project root with the existing source models and classified snapshot.

    python3.14.exe -B -S pipeline.py local --source output/barracks-v3-review/model.ldr --snapshot barracks-us-20261228.csv --supports roof-study.json
    python3.14.exe -B -S pipeline.py local --source output/barracks-3ps/model.ldr --snapshot barracks-us-20261228.csv --supports roof-preserve.json

For each printed study ID run the following with the approved local LeoCAD and then run the benchmark once for both.

    ./review_cad.ps1 -Study ID
    ./review_mesh.ps1 -Study ID
    python3.14.exe -B -S deck_benchmark.py
    python3.14.exe -B -S -m unittest

The benchmark rebuilds both studies, checks the CAD hashes and costs, and verifies build/deck-studies.zip. Intermediate meshes remain local. LeoCAD 26.12 with geometry by LDraw.org contributors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
