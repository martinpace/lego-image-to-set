# lego-image-to-set

Turn reference images into physically buildable custom LEGO designs. The first experiment tests digital construction and inventory before adding image interpretation.

## Run locally in PowerShell

```powershell
python3.14.exe -B -S -m unittest -v
python3.14.exe -B -S prototype.py
```

Uses only the installed Python standard library. Regenerates ignored `build/tower.ldr` and `build/inventory.csv`. Keep manual edits elsewhere. Expect a 4×4-stud tower with 16 red and 4 white 2×4 bricks. The CSV is an LDraw inventory only.

The reader accepts just this fixture dialect. It checks nominal stud cells, full support above the base and final connectivity through vertical contacts. The first two bricks sit loose until the next course bridges them. Model Y=0 is the first course's top surface. No mesh, clutch, load, tipping or physical tests.

Run `./inspect_tower.ps1` after generation on the approved LeoCAD installation to compare the exported inventory and render four views in a new timestamped build directory. See [review results](STATUS.md).

## Project guide

- [Progress](STATUS.md) and [milestones](ROADMAP.md)
- [Architecture](ARCHITECTURE.md) and [technology evidence](RESEARCH.md)
- [Decisions and approvals](DECISIONS.md) and [agent rules](AGENTS.md)

## Milestone 2

See [Amber Cache](CHEST.md) for the 153-piece model, reproduction commands and validation limits.

## Milestone 3

[US procurement snapshot and manifest generation](PROCUREMENT.md) for Amber Cache v4.
