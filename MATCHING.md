# Character and animal studies

The matcher takes a reviewed scene and a human or AI-authored trait brief. It enumerates combinations in a small curated library. Required traits and declared host interfaces filter candidates before weighted preferences rank them. A missing required trait can leave no suitable result. Scores reflect the brief, with no statistical meaning. A catalog match never authorizes an order.

## Ranch vignette

Prefer the black articulated horse with printed brown bridle and reddish brown saddle. The darker saddle is a credible alternative. Brown leather and a more expressive stance are artistic preferences. No separate reins or rider are justified by the cropped reference.

| Comparison | Width × depth in studs | Tradeoff |
| --- | --- | --- |
| Articulated with either saddle | 3.391 × 9.029 | Natural staggered stance |
| Classic with either saddle | 3.391 × 9.106 | Straighter legs and stronger white markings |
| Brick study | 2 × 8 | 14 parts, simplified head and tail, exceeds 12-part combined allowance |

Use a provisional 6 × 10 reservation at x=22, z=19 for the molded option. That would extend the vignette to 56 × 39 studs. Keep the original layout intact until a placement review checks feet, the right rail, actual turned pose and support. The ten-stud depth rounds up the nominal geometry. The CAD files use local origins. The tests check both horse studs at ±10 LDraw units and saddle underside at the nominal seating plane. This does not prove cavity clearance or clutch.

## Human portrait

The separate WebP benchmark maps hair, beard, shirt and jeans to four catalog assemblies. A classic yellow head and hands are a style choice. The printed grin and lighter beard differ from the source. Black arms lose short sleeves. Plain blue legs lose wear, belt and footwear. Hands remain outside the pockets. The photo is independent of the ranch. The synthetic miner tests handheld tools and headwear separately.

## Reproduce in PowerShell

Run from the project root with the bundled Python, NumPy, Pillow and the approved local LeoCAD library. Generate the [ranch scene](SCENE.md) first. The source JSON must match the pinned hash. Review changes before rebinding a new revision.

```powershell
$python=Join-Path (Split-Path (Split-Path (Split-Path (Get-Command node).Source))) 'python\python.exe'; & $python -B pipeline.py scene --view human-scene.json --source "$HOME/Downloads/human_example.webp"
& $python -B pipeline.py match --view human-match.json --source build/scene/3c282409744d3b5b/scene.json
& $python -B pipeline.py match --view horse-match.json --source build/scene/5d835e869c11e367/scene.json
& $python -B pipeline.py match --view miner-match.json
```

Open review.html inside the printed match directory. matches.json records the brief, subjects, source links, library digest, component decisions and exclusions. Illustrated options use LDraw surface projections with approximate shading and depth sorting. Preview artifacts are possible. Measurements use the nominal mesh in its supplied pose. No detailed intersection or physical testing has occurred.

## Extension and evidence

Add slot entries in [special-parts.json](special-parts.json) with a local file, LDraw color, traits, named host port and any required host slots. Use null history for unresolved variants. Provide subject IDs, hard requirements, positive integer preference weights and optional translations in LDraw units as in [human-match.json](human-match.json). Omit translations for ranking alone. The current pose writer assumes aligned axes. A hand tool needs separate pose engineering. Use small candidate pools since search enumerates the product. Unrepresented anatomy such as tentacles should remain an unmet requirement.

Historical references checked 2026-12-29 include the [articulated horse](https://www.bricklink.com/catalogItemIn.asp?P=10352c01pb03&colorID=11&in=S&ov=Y&srt=0&srtAsc=A&v=1), [classic horse](https://www.bricklink.com/v2/catalog/catalogitem.page?P=4493c01pb02), [brown saddle](https://www.bricklink.com/catalogItemIn.asp?P=4491b&colorID=88&in=A) and [black saddle](https://www.bricklink.com/catalogItemIn.asp?P=4491b&colorID=11&in=A). The portrait uses [hair](https://www.bricklink.com/v2/catalog/catalogitem.page?P=40233), [printed head](https://www.bricklink.com/v2/catalog/catalogitem.page?ccName=6043832&id=90270&idColor=3), [torso](https://www.bricklink.com/v2/catalog/catalogitem.page?id=40688) and [legs](https://www.bricklink.com/v2/catalog/catalogitem.page?ccName=9341&id=940&idColor=7). Historical evidence concerns appearance and color at catalog granularity. Internal mold revisions, exact LEGO element IDs, current US Pick a Brick availability, quantities and pricing remain unresolved.
