# Amber Cache · Milestone 2 · 2026-12-28

Selected the single chest in the header of Mojang's [Block of the Week](https://www.minecraft.net/en-us/article/block-week-chest). [Original image](https://www.minecraft.net/content/dam/minecraftnet/archive/0832298a4b18ee9b46cbdda6db6827fa-chestheader2.png?v=1712631843205) saved locally as build/chest-reference.png, excluded from Git. Ignore grass and neighboring chests. The supplied Empires Mod barracks is a separate subject. Owner delegated design selection.

## Concept handoff

For an optional future concept study, show a square closed treasure chest from slightly above with the latch and left side visible. Preserve its near-cubic silhouette, black outline, golden pixel highlights, dark horizontal seam about two thirds up and centered light gray clasp. Use exposed studs, plain bricks and neutral lighting. No scenery. No external generation performed. The design was interpreted manually and programmed for this subject.

Assume matching rear panel, equal depth and width, hollow underside and fixed lid. Body 12×12 studs by ten brick courses (nominally 96 mm cubed before studs), latch projects one stud. Thickened edges and sparse yellow highlights approximate the texture. No usable storage or moving hardware.

## Reproduce

Run in PowerShell from repository root with the approved local LeoCAD installation.

```powershell
python3.14.exe -B -S chest.py
python3.14.exe -B -S -m unittest
./inspect_chest.ps1 -Revision 4
```

The generator writes disposable models and CSVs under build/chest-v1 through v4. Each CAD run creates a timestamped review with four views, logs and an independent parts.csv. The latch faces positive Z, LeoCAD's back preset. Early preview cameras faced away from the latch. Current script uses the latch side for all revisions.

| Revision | Pieces | Result |
|---|---:|---|
| 1 |155| Plain orange panels and flush latch |
| 2 |155| Projected clasp and yellow grain. Alternating corner widths looked uneven |
| 3 |149| Straight 2×2 posts. Orange 2×10 stock risk |
| 4 |153| Selected. Four concealed black beams and segmented orange edges |

## Evidence

Historical color screening from BrickLink known colors on 2026-12-28. Numbers below are LDraw colors. No claim of current availability or exact mold mapping.

| Brick | Colors |
|---|---|
| [3001](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3001&idColor=4) | Black 0, yellow 14, orange 25 |
| [3002](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3002&idColor=86) | Black, orange, light bluish gray 71 |
| [3003](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3003&idColor=4) | Black, yellow, orange |
| [3004](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3004&idColor=11) | Black |
| [3006](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3006&idColor=4) | Black. Orange had much narrower historical coverage |
| [3010](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3010&idColor=4) | Black, orange |

Accepted digital candidate build/chest-v4/chest.ldr SHA-256 7D4C2D18084BCDE078B052943DDB32BE327A93D60DEED892F08FC13E01068FDB. LeoCAD 26.12 with the library recorded in STATUS.md matched all 13 rows twice. Reviews 122149 and 122158 on 2026-12-28 produced identical front, side and top PNGs. Angled images differed at 111 of 518400 pixels. Use model and BOM checks for regression, avoid exact angled PNG hashes.

## Engineering limits

Reader limited to generated upright rectangular bricks. Checks grid, one height per course, occupied cells, nominal vertical contacts, final connectivity and vertical placement order. Bearing heuristic requires at least two contacts above the base with center inside their axis-aligned bounds. The four 2×10 spans bridge eight open studs with one stud row at either end. Assemble on a flat surface and keep the loose foundation aligned through the upper ties. Check corner separation, beam deflection when pressing down, finger access and latch retention in a physical trial. No stress simulation or physical verification. Ten courses are sequencing groups, not a finished booklet.
