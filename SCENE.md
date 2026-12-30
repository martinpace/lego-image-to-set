# Scene interpretation · ranch study

Open the generated review locally. Select a scope, then a subject in the index. Gold outlines the evidence even for an omitted subject. Teal outlines show included regions. Compare against the top view, where only included subjects occupy space. The private HTML embeds the original image. Keep it local.

| Scope | Included records | Planning envelope in studs | Model plus allowances |
| --- | ---: | ---: | ---: |
| House | 1 | 56 × 32 | 1,611 measured |
| Vignette | 6 | 56 × 37 | 1,620–1,648 |
| Diorama | 14 | 64 × 48 | 1,763–2,092 |

Only the house exists in CAD. Its count comes from the pinned [40 × 20 study](RANCH.md). The other ranges add independent, hand-assigned allowances for representation choices. They exclude unplanned reinforcement and are neither limits nor validated bills of materials. Cost remains unknown.

**Recommend the vignette for the next comparison.** Keep the central steps clear. The horse and saddle establish the subject at right, the casks balance it at left, and the wheel and lamp give the porch a sense of scale. Reserve six by eight studs for the horse, extending five studs beyond the front of the house envelope. The cropped silhouette and foreground perspective make a direct width conversion unreliable. Check the horse against the rail and door before selecting a size. No figure is clearly visible. Do not add a rider as observed evidence.

The house scope isolates the architectural baseline. The diorama adds secondary domestic details, ground cover, a tree and a tentative shed. The shed could disappear behind the canopy in a front view. Test that sightline before building it. Distant hills and sky remain display context throughout.

## Reproduce locally

Use the existing bundled Python with Pillow and generate the preferred timber study first if absent.

```powershell
$python=Join-Path (Split-Path (Split-Path (Split-Path (Get-Command node).Source))) 'python\python.exe'; & $python -B pipeline.py scene --source "$HOME/Downloads/rdr2_house.jpg" --view ranch-scene.json --prior build/timber/b9e155ed17e5a550/20/model.ldr
```

The command prints a content-addressed directory under ignored `build/scene`. Keep `scene.json` and `review.html` together for review. The JSON records the image, observations and optional model digests. It contains no source image bytes.

## Adapting the input

Copy [ranch-scene.json](ranch-scene.json) for a new local study. An AI assistant or designer supplies the semantic interpretation. The compiler measures regions and computes scope comparisons. It cannot detect or name new subjects unaided.

- Supply the JPEG or PNG digest, raw pixel dimensions and a horizontal calibration span [left pixel, right pixel, intended studs]. Treat projected width as an image comparison only. Region colors mix foreground and background.
- Give each subject a unique lowercase ID, category, visible evidence, confidence, importance from 1 to 5, proposed strategy and pixel box [left, top, right, bottom]. Box edges at right and bottom are exclusive. A group can cover several objects.
- Use an empty relation for a root. Otherwise end the relation with the parent ID. Keep one parent per subject and avoid cycles. Attachments may inherit their parent's space. Other relationships can be described in evidence.
- Order scopes from narrow to broad. The zero-based first index sets the earliest inclusion. A null value excludes the subject throughout and the strategy should explain why. Inclusion is a creative choice independent of confidence.
- Plans are [x, z, width, depth] in studs with positive z toward the viewer. They are manually proposed reservations. Overlap can indicate different heights or a conflict. No collision, support, pose or access check runs here.
- Assign incremental piece ranges once per subject, excluding separately counted accessories. Unknown ranges propagate to unknown totals. Omit the model field and --prior together for an unbuilt scene. One optional pinned flat LDraw component can supply a measured count. This does not revalidate its geometry.

The synthetic pilot and tool test checks transfer of the data structure only. A clear human or humanoid reference and genuine variant comparison remain necessary.
