# lego-image-to-set

[Phase 22 vehicle proportion optimization](PROPORTIONS.md) · [Single-cab draft](build/composition/3dcdfa6338a167bc/draft.zip)

[Phase 21 frozen single-cab benchmark](PHASE21.md)

[Phase 20 pickup architecture](BODY.md) · [Draft package](build/composition/baaee66b0a578f41/draft.zip)

[Phase 19 frozen pickup evaluation](PHASE19.md) · [Measurements](build/phase19/results.json)

[Phase 18 vehicle synthesis](SYNTHESIS.md) · [Utility truck draft](build/composition/aeba6d644103c1a7/draft.zip)

[Phase 17 frozen truck evaluation](PHASE17.md) · [Private reference annotations](build/vehicle/8ecafa63b5df032d/reference.html)

[Phase 16 GT Grid](GT-GRID.md) · [Race car and drivers](build/composition/ed69831d73773f33/draft.zip)

[Phase 15 frozen vehicle-scene evaluation](PHASE15.md) · [Private annotations](build/phase15/review.html)

[Phase 14 Roadside](ROADSIDE.md) · [Illustrated review](build/composition/7b3d731bd659af7c/assembly.pdf) · [Draft package](build/composition/7b3d731bd659af7c/draft.zip)

[Phase 13 frozen evaluation](PHASE13.md) · [Private observation review](build/phase13/review.html)

[Phase 12 composition guide](COMPOSITION.md) · [Backyard draft](build/composition/24be1b742c78bc82/draft.zip) · [Synthetic courtyard](build/composition/6524bb0d4217bec5/draft.zip)

[Phase 11 mixed-scene benchmark](GENERALIZATION.md) · [Backyard comparison](build/gathering/index.html) · [Provisional PDF and CAD package](build/gathering/phase11.zip)

[Phase 10 assembly review](build/production/index.html) · [Provisional CAD and PDF package](build/production/phase10.zip) · [Validation method](PRODUCTION.md)

Open [Phase 9 creative review](build/concepts/index.html) to compare six CAD directions against the two owner references. [Method and results](CREATIVE.md) · [Portable review without photographs](build/concepts/phase9.zip)

The [Phase 8 parts and construction study](PARTS.md) uses [phase8.json](phase8.json). Open build/parts/index.html for the searchable registry and five comparison drafts.

Start with the [Phase 7 project workflow](UNIFIED.md) and [example brief](phase7.json). Open build/unified/index.html after generation.

Turn screenshots, photographs and drawings into physically buildable custom LEGO sets. The designer can request a single subject, a small vignette or an entire scene. People, aliens, animals, vehicles and props can carry as much of the scene's identity as a building.

The [design philosophy](VISION.md) defines the goal. The [roadmap](ROADMAP.md) separates proposed capabilities from completed studies. The [scene study](SCENE.md) compares three scopes from one assisted interpretation.

## Run the original tower baseline locally in PowerShell

```powershell
python3.14.exe -B -S -m unittest -v
python3.14.exe -B -S prototype.py
```

Uses only the installed Python standard library. Regenerates ignored `build/tower.ldr` and `build/inventory.csv`. Keep manual edits elsewhere. Expect a 4×4-stud tower with 16 red and 4 white 2×4 bricks. The CSV is an LDraw inventory only.

The reader accepts just this fixture dialect. It checks nominal stud cells, full support above the base and final connectivity through vertical contacts. The first two bricks sit loose until the next course bridges them. Model Y=0 is the first course's top surface. No mesh, clutch, load, tipping or physical tests.

Run `./inspect_tower.ps1` after generation on the approved LeoCAD installation to compare the exported inventory and render four views in a new timestamped build directory. See [review results](STATUS.md).

## Project guide

- [Vehicle recognition and construction](VEHICLE.md) covers the Northern Faction APC, wheelbase search and mechanical checks.

- [Specialized connector and motion studies](MECHANICS.md) cover the revised ranch horse, wagon wheel, hinges, axles and clips.

- [Closed-loop visual refinement](REFINEMENT.md) documents the compact ranch revisions and remaining fit questions.

- [Matched-view fidelity assessment](FIDELITY.md) compares three ranch models to the supplied screenshot.

- [Scene scale and resource comparison](RESOURCES.md) covers the 48-option ranch study.

- [Removable scene modules](ASSEMBLY.md) combine a host model with props, terrain and a matched animal.

- [Character and animal matching](MATCHING.md) covers isolated figure studies and specialized accessories.

- [Progress](STATUS.md) and [milestones](ROADMAP.md)
- [Architecture](ARCHITECTURE.md) and [technology evidence](RESEARCH.md)
- [Decisions and approvals](DECISIONS.md) and [agent rules](AGENTS.md)

## Milestone 2

See [Amber Cache](CHEST.md) for the 153-piece model, reproduction commands and validation limits.

## Milestone 3

[US procurement snapshot and manifest generation](PROCUREMENT.md) for Amber Cache v4.

## Milestone 4

[Assembly booklet](output/pdf/Amber-Cache.pdf) and [per-element reconciliation](output/pdf/Amber-Cache-audit.csv). US Letter, 16 pages. Print in color at actual size. Diagrams show stud counts, not physical scale.

Rebuild from the project root with the approved LeoCAD 26.12 installation and Codex bundled Python. If the ignored model and ordering files are absent, run chest.py and procure.py first. These commands are offline. Run in sequence and stop on any error.

```powershell
python3.14.exe -B -S book_model.py
./render_book.ps1
$runtime = Split-Path (Split-Path (Split-Path (Get-Command node).Source))
$python = Join-Path $runtime 'python\python.exe'
& $python -B booklet.py
```

book_model.py verifies the model digest and placement multiset, then splits courses 9 and 10 without changing any poses. LeoCAD renders cumulative stages. booklet.py draws the plans from the same transforms with positive Z toward the builder and negative X to the right. It extracts quantities, sizes and colors from the finished PDF and checks each step against its model placements and totals against the saved CSV and preview. Rerender after any sequence change to avoid stale images. Captions and layout are specific to v4.

## Milestone 5 preparation

[Physical verification protocol](PHYSICAL-VERIFICATION.md) · [Fillable test record](output/pdf/Amber-Cache-test.pdf)

The Amber Cache trial is deferred by owner choice. No action or purchase is needed. Digital development continues with Milestone 6. For a future test, copy the blank form into a private run folder and follow the protocol. Regenerate the blank with the same bundled Python as the booklet using `& $python -B verification_form.py`. The generator checks the booklet digest and the 13-step audit against the saved preview.

## Milestone 6 · Shared pipeline

Run from the repository root on the existing Windows workstation. [Brenodi design review](BARRACKS.md) records reference assumptions and weak points. No network, account or new dependency required.

```powershell
python3.14.exe -B -S -m unittest
./build_project.ps1 barracks
```

Choose tower or chest instead for the original regression models. For another local input use `./build_project.ps1 local -Source .\build\tower.ldr`. Use only supported flat files with explicit steps. Generated folders are disposable. Preserve hand edits separately. Use `python3.14.exe -B -S pipeline.py barracks` for analysis alone without CAD or PDF generation.

The full command compiles the model to build/pipeline/<project>, compares LeoCAD output, renders each step, writes output/<project>/assembly.pdf and packages build/<project>.zip. Generated benchmark outputs are ignored by Git. The shared chest guide uses the ten original courses. The previously reviewed 13-step booklet in output/pdf remains the physical test reference.

Current limits include single-height additions per guide step, at most eight variants per step, the palette in guide.py and the allowlist in engineering.py. The new guide is a digital study. No new PAB upload is authorized.

## Brenodi barracks v2

Run `./build_project.ps1 barracks-v2` for the separate 770-piece study. See [design and verification notes](BARRACKS-V2.md). Use `barracks` for the original 200-piece study. The v2 ZIP is build/barracks-v2.zip. Front, overhead and perspective views, model, guide and records are under output/barracks-v2. Both versions use the shared engine. The dated catalog evidence is for part families, with no new stock checks.

## Brenodi barracks v3

Run `./build_project.ps1 barracks-v3` from the project root in PowerShell 7 to generate build/barracks-v3.zip and output/barracks-v3. See [the v3 study](BARRACKS-V3.md). The first full build exports the local LeoCAD mesh and compiles StudioView.cs in memory with Add-Type. Its 2400 x 1800 CPU render is cached as a raw RGB file keyed by OBJ digest. Use a new build folder or archive the cached RGB before changing rendering parameters or shader code. No external service is used. The original studies remain separate.

For geometry checks only, run `python3.14.exe -B -S pipeline.py barracks-v3`. Step coordinates for a forward fitting designate its host row and host top in plates. The height for clip-mounted bars is the clip plate top. These placements use the specialized conventions described in ARCHITECTURE.md.

See [support studies](SUPPORTS.md) for automatic span reporting, budgeted internal wall selection and the offline benchmark.

[Roof deck studies](DECKS.md) cover joint wall and plate searches, seam scoring, grip clearance and benchmark reproduction.

[Reference image workflow](REFERENCE.md) covers the industrial hall generator, [local calibration page](calibrate.html), parameter overrides and three verified scales. The image command uses the existing bundled Python with Pillow.

[Radial building workflow](REFINERY.md) covers the second architectural benchmark, the Brenodi refinery, and a separate window-pattern control.

[Refinery V2](REFINERY-V2.md) includes the reinforced foundation, paired bar connections, CAD views, booklet and local packaging workflow.


[Refinery V3](REFINERY-V3.md) adds rounded housings, longer ramp slopes and a split crown. Local files are in output/refinery-v3 and build/refinery-v3.zip.


[Refinery V3P](REFINERY-V3P.md) includes six standalone separator builds, the installation sequence and a US pricing comparison. See output/refinery-v3p and build/refinery-v3p.zip.


[Interior cost optimizer](INTERIORS.md) automatically classifies enclosed geometry, searches local structural edits and compares CAD exports against the source. Run pipeline.py local --interior with a classified catalog.


[Architectural design framework](FRAMEWORK.md) describes editable briefs, supported component relationships, hard requirements, design revisions and the five-study CAD review in build/design-review.zip.


[AI-assisted visual interpretation](INTERPRETATION.md) uses a semantic observation file and local pixel measurements to produce a reviewable elevation, uncertainty report and stud-grid comparisons.


[Timber construction strategies and ranch studies](RANCH.md) cover the 40-stud facade, two shell depths, reusable component library, digital checks and local comparison.
