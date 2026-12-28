# Span analysis and support studies

**Keep 03PS as the booklet model.** The automated alternative demonstrates a lower-cost way to meet the same main deck gap target while keeping the original plates. Its ten extra courses make the 03PS booklet incompatible.

| Measure | Original 03P | Automatic | Manual 03PS |
|---|---:|---:|---:|
| Pieces | 998 | 1,068 | 1,054 |
| Steps | 107 | 117 | 107 |
| Main deck stud positions supported | 144/480 | 240/480 | 240/480 |
| Longest unsupported run across main deck | 7 | 3 | 3 |
| Partial bearings across model | 31 | 31 | 17 |
| Historical US parts subtotal | $205.47 | $229.17 | $231.79 |

The automatic study ranks 36 improving layouts. Its first valid choice puts walls at zero-based x 14–15 and 23–24 between z 2 and 25. At steps 75–84 it adds 20 dark gray 2 × 4 bricks ($4.20) and 50 dark gray 2 × 8 bricks ($19.50). The wings retain all original seams. Hand access down into the shell needs review. The automatic candidate passed the LeoCAD inventory comparison and mesh screen with 884,224 triangles, zero detected strict crossings and two flush bracket interfaces. Nominal contacts and straight-line approach checks cannot establish actual stiffness, clutch, hand clearance or safe handling. No physical trial.

## Reuse

Every engineering export now writes spans.json. Each partially supported ordinary piece has a one-based step and placement index, zero-based unsupported coordinates and maximum contiguous runs for each axis. A bridge has bearings at both ends, an overhang has one and an unborne line has none. Measurements use earlier studs at the same interface height. Ground pieces rest on the work surface. Special fittings use the separate connection checks. The largest single-piece bridge anywhere in comparison.csv can differ from the gap across a selected deck.

Run from the workspace root in PowerShell.

    python3.14.exe -B -S pipeline.py local --source output/barracks-v3-review/model.ldr --supports main-deck.json --snapshot barracks-us-20261228.csv

The output directory under build/supports is keyed by the source, policy and snapshot bytes. Use a canonical flat LDraw model in the supported subset with its floor at zero. Edit a copy of main-deck.json for other designs.

- rect is [left, rear, right exclusive, front exclusive] in studs. Choose a continuous deck and an interior volume where additions are acceptable. Exclude rooms, openings and movable features.
- bottom and top are plate heights above the floor. The difference must be a positive multiple of three. The walls need full foundation support or ground contact.
- across selects x or z. Walls run perpendicular to that axis. Search limits are 64 studs across, 128 along and up to three parallel two-stud walls.
- target is the desired maximum unsupported run. budget_cents limits added parts. colors lists permitted LDraw codes. The benchmark assumes three studs, $25 and dark gray. These are design preferences, not strength ratings.
- Use a classified CSV like the included dated US snapshot. Only pick rows with valid positive prices qualify. Prior unclassified snapshots require review. Missing listings prevent a complete estimate. No live quantity checks, fees, spares or purchases are included.

A shortest-path search prices two repeating courses with no coincident internal seams, using straight 2-wide bricks of lengths 2, 3, 4, 6, 8 or 10. It minimizes cents then piece count. The search ranks clear wall combinations by unmet target, spend, gap and coordinates. It validates candidates in order and stops at the first passing layout. A partial improvement may miss the target. Inspect target_met and reason in study.json. An unchanged study preserves the source bytes. The search does not change existing parts, replate decks, model arbitrary trusses or optimize assembly order. The original source steps remain in sequence. Review all changes before adopting a new revision.

## Reproduce the benchmark

After the command above, substitute the printed directory name for ID. Run the CAD stage with the approved local LeoCAD. The benchmark expects both 03P and 03PS outputs and the original snapshot.

    ./review_cad.ps1 -Study ID
    ./review_mesh.ps1 -Study ID
    python3.14.exe -B -S support_benchmark.py
    python3.14.exe -B -S -m unittest

The benchmark checks hashes, costs and inventory and writes build/support-study.zip. The CAD audit uses the existing barracks material and fitting profiles. Other projects require their own CAD review. LeoCAD 26.12 and LDraw.org contributor geometry under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
