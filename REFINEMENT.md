# Closed-loop ranch refinement

Open the private review.html and switch between the compact baseline and three accepted revisions. The source screenshot stays in that local file. The separate study.zip omits the screenshot and includes CAD, matched projections, inventory and audit records. Use scene/model.ldr for the visual winner. The four assemblies remain separate.

| Iteration | Pieces | Loss at 1,900 px | 1,500 px | 2,600 px |
| --- | ---: | ---: | ---: | ---: |
| Compact baseline | 1,446 | 0.48195 | 0.48326 | 0.49316 |
| Lower entry | 1,410 | 0.43789 | 0.43944 | 0.45299 |
| Raise glazing | 1,417 | 0.40546 | 0.40512 | 0.42292 |
| Reposition props | 1,419 | 0.38083 | 0.37750 | 0.39044 |

The nominal weighted error decreased by 21%. That describes the [measurement](FIDELITY.md) on this reference. It does not establish a percentage improvement in perceived realism. All three cameras participate in selection. They are not independent validation images.

## How the loop works

[The search](refinement.py) calls an evaluator and a proposal function. Each round uses the current winner's signed landmark offsets and color discrepancy to select bounded edits. It skips previously visited states, records failed candidates and accepts only trials improving every camera by more than 0.0001. Among eligible trials the lowest mean loss wins. The search stops after a round without an improvement or five rounds. It explored nine edits plus the baseline. The last trial raised the header by one brick and lost at all three views.

[The ranch adapter](refine_ranch.py) supplies the construction choices. They are deliberately narrow. The runner verifies the original CAD digest and reproduces all original view metrics before accepting any change. It regenerates the shell, checks its round trip, contacts, insertion order, connectivity and eight-stud span limit, and applies the existing plate-boundary, stud and approach checks. Scores use the same semantic tags, camera anchors and weights as the previous study. The final candidate receives separate mesh checks. A visual acceptance is provisional and never authorizes a physical release.

- Lowering the header by six plates also removes matching roof infill. The front gable has two recessed bays under a 2 × 8 bridge with a center post. The front posts use dark tan. Recesses retain a backing wall. The loop does not independently score porch openness.
- Two plates of window trim move from above the glazing to below it. The left window overlap rose from 0.590 to 0.831. The window bank rose from 0.456 to 0.647.
- The barrels move three studs right and the horse two left. The lamp rises two bricks and shifts one stud left with the wheel. Lamp overlap rises from zero to 0.258. The wheel still misses the reference box. The mounting plate preserves stair access. Siding texture remains unchanged.

## Engineering disposition

The host contains 1,388 pieces across 123 steps, connected from step 15. The LeoCAD mesh has zero strict crossings and zero non-mating path flags. Partial bearings increase from 98 to 99. The maximum bridge remains eight studs. The full scene reconciles to 56 color and part combinations. US pricing is incomplete.

The combined mesh has two unresolved interfaces. The probe compares the baseline and revised horse modules side by side with identical relative placements. Both show 11 triangle crossings at the footplate and 34 at the saddle. A diagnostic classic horse with its grid offset shows zero and 52 respectively. These are triangle counts, not independent defects. The probe cannot distinguish manufacturing tolerances from incorrect geometry or physical interference. Retain the original animal pending connector review. Test the taller lamp for leverage and the gable bridge for rigidity before a physical build. No physical trial has occurred.

## Reproduce locally

Run after the compact [fidelity study](FIDELITY.md). Substitute the printed study ID when inputs change. The final two checks require the local CAD exports.

```powershell
$python=Join-Path (Split-Path (Split-Path (Split-Path (Get-Command node).Source))) 'python\python.exe'; & $python -B pipeline.py refine --source "$HOME/Downloads/rdr2_house.jpg" --view vignette.json --prior build/fidelity/94322ae2ad3502a3 --supplement build/matches/f171320f607b97df/option-1.ldr
.\review_refinement.ps1 -Study 86e8fc2523e265f8
.\probe_mount.ps1 -Study 86e8fc2523e265f8
python3.14.exe -B -S verify_refinement.py build/refinement/86e8fc2523e265f8
```

results.json includes every trial and its parent. audit.json records the final checks. The probe CSV uses zero-based groups, seven parts per module in baseline, revised and alternate order.
