# Phase 12 · Composing a gathering

Use the existing local Python and LeoCAD setup. Run from the workspace root.

    python pipeline.py compose --source backyard12.json
    python pipeline.py compose --source courtyard12.json
    python -m unittest test_composition

The compiler prints the output directory under build/composition. Each draft.zip includes the input composition brief, CAD model, studio render, PDF, assembly log, inventories, motion evidence, report and checksums. Keep the original photo in Downloads and the observations file in this repository for regeneration. No source photograph is packaged. Reports are provisional and never authorize release.

## Brief contract

Use [backyard12.json](backyard12.json) for assisted image observations and [courtyard12.json](courtyard12.json) for synthetic roles. The former uses the Phase 11 observations format, including a house scale basis and hand-authored boxes. For a synthetic cast each value gives kind, leg color, shirt color, hair or hat file number, and hair color. Use the demonstrated local parts and minifigure scale. The budget is a hard piece ceiling. A failed ceiling cannot trigger a cheaper substitute.

The compiler lays out a 48 by 32 stud lawn. X increases rightward and Z toward the viewer. Provide finite integer coordinate choices for each movable object. A unique object id links a recipe to a subject. A porch provides a deck position before canopy installation. A barbecue supplies a facing operator position six studs to the right or left. Dining supports an optional meal and up to six unique adult diners, with chairs facing the tabletop. Short child legs cannot use the sitting pose. Free figures face front, rear, left or right. Every figure must have one role. Relations compare object centers using left, right, ahead or behind. Garden strips and lawn bridges reserve space.

The search enumerates seat permutations and uses branch and bound over root positions. It minimizes summed projected errors for variable anchors. Equal-cost synthetic layouts follow input order. Mesh failure excludes a complete layout and retries up to twelve times. Only the best seat permutation per root position is considered. This is a bounded search. Changing scale, introducing an unseen object class, adding handheld equipment or designing a different house still requires engineering work. Furniture and character placements vary while the underlying recipes remain fixed.

## Regression evidence

The extracted recipes reproduce the original Phase 11 spread CAD SHA-256 starting 74cdf5bdfd85c58e. The new draft retains identical inventory and all seven relationship checks. The fixed 16-anchor proxy described in GENERALIZATION.md falls from 95.33 to 70.84 pixels. The red-shirt diner moves to the correct side. The elder moves farther from the reference. The porch and compressed roof remain approximations. An earlier 69.86 px candidate intersected foliage and was rejected. The right border now reserves another stud.

| Draft | Pieces | Variants | Groups | Internal static pairs | Insertion hits | Pieces lacking positive evidence |
|---|---:|---:|---:|---:|---:|---:|
| [Barbecue](build/composition/24be1b742c78bc82/draft.zip) | 375 | 68 | 53 | 14 | 8 | 297 |
| [Synthetic courtyard](build/composition/6524bb0d4217bec5/draft.zip) | 325 | 46 | 40 | 7 | 4 | 260 |

No detected cross-subject crossings. Internal headwear and hip interfaces remain under review. Figures and fruit rest loose on tiles. Static surfaces, sampled paths and coarse neighbor checks cannot establish clutch or stability. Only eight pieces in each model have snapshot prices. Live stock, full pricing, physical fit and creative acceptance remain open.

The courtyard uses a second table without food, fewer diners, a standing child and no grill. Its positions are specified in the brief. It establishes data-driven recombination, not unseen-image generalization. The next test should freeze the compiler and use an independently annotated new image. Record unsupported classes before adding any more recipes.
