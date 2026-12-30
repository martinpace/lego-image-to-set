# Removable scene modules

The vignette extends the [ranch](RANCH.md) with the [horse study](MATCHING.md) and two groups of props. Its four independent assemblies occupy a nominal 56 × 39 studs. Move them separately. No continuous landscape or figure was added.

| Assembly | Pieces | Design decision |
| --- | ---: | --- |
| House | 1,611 | Preserve every original placement and step |
| Casks | 7 | Three upright casks avoid loose rolling parts. Leaves and stones break up the ground. |
| Equipment | 15 | A staggered wheel support keeps the deep pin housing clear. The lamp stands on its own post beside the stairs. |
| Horse | 7 | The 6 × 10 ground plate accommodates the selected pose, saddle and sparse ground cover. |

The porch tiles offer no exposed studs for props. This shifts the wheel and lamp forward from their observed positions. The upright barrels simplify the mixed orientations in the image. The horse faces directly toward the house. The right plate is deliberately separated from the stairs. The extra terrain pieces are design additions.

## How to reuse

Start with [the layout](vignette.json). Bind the reviewed scene and flat LDraw host by digest. Assign each included subject once. Set limits and a protected path as left, rear, right and front edges. The origin is the host center on the ground. Positive Z faces the viewer. Each plate uses local stud coordinates from its rear left corner. Entries select a recipe, LDraw color and center. The mount preserves the matched colors. The wheel color controls its rim and the lamp color controls its post.

The search chooses the nearest available integer origin to each target in list order. Omit a target to inherit the first subject's plan. It rejects a straight approach from the front if it intersects the reserved path, a prior plate or any projected host part box. Overhead projections can reject usable placements. No global optimality or hand clearance is implied. Repeat recipes to populate a plate. Additional animal poses need their own socket definitions.

The library check measures module bounds and inter-prop box interference, tests nominal base height and checks distinct base studs. Horse foot tube centers are derived from the installed LDraw subassembly offsets with up to 0.011 stud tolerance for rounding. Wheel axis and nominal pin seating are regression tested. Detailed mating surfaces, grip, wheel retention, post leverage, intermediate stability and physical testing remain open. Historical and US supply checks are incomplete. The original host checks are unchanged.

## Reproduce

Use the approved local LeoCAD installation and the existing bundled Python. Generate the source studies first if absent. Substitute the printed study ID for the last two commands when changing inputs.

```powershell
$python=Join-Path (Split-Path (Split-Path (Split-Path (Get-Command node).Source))) 'python\python.exe'; & $python -B pipeline.py assemble --view vignette.json --source build/scene/5d835e869c11e367/scene.json --prior build/timber/b9e155ed17e5a550/20/model.ldr --supplement build/matches/f171320f607b97df/option-1.ldr
.\review_assembly.ps1 -Study 3ef807abc02992de
python3.14.exe -B -S assembly_review.py build/vignette/3ef807abc02992de
```

Extract study.zip before opening review.html. The combined model appends one display step per module. These steps are for inspection. They do not constitute detailed assembly instructions.
