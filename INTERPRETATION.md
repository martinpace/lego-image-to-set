# Visual interpretation · Ranch house

Open build/interpretation/977d8d3e136cea72/review.html. Toggle the source, interpretation and projected elevation. The local review includes the supplied JPEG. The portable interpretation.zip omits the photo. Extract it and open summary.html to inspect the derived geometry, measurements and grid studies.

## Design direction

Preserve the contrast between the low main roof and the tall, open gable projecting toward the viewer. Keep the paired front posts, king post, crossbeam and horned skull together. The one narrow left window and right window bank give the front its asymmetry. Preserve the porch, steps and side canopies. Keep the partially hidden right dormer tentative. The horse, loose props, trees and background building are outside the design scope.

The front wall measures about 1,162 reference pixels between the selected edges. The projected gable spans approximately 52% of that width. Its roof lines intersect at (912, −7), just above the crop. The suggested three-unit bank uses a projected width ratio of 3.07 relative to the single window. That agrees with the visual reading under an equal-width assumption. Three wall patches show 14, 14 and 13 pixel periodicity after lighting correction. The estimated spacing gives a siding cue, not a literal brick course count.

## What is automated

Codex examined the supplied image and provided a semantic hypothesis, landmark search strips, assumed depths, palette patches and exclusions in house-observations.json. No user calibration or external model was used. The local algorithm refines nearby boundaries, checks support and stability, extrapolates intersections, samples colors, estimates repeated texture, compares window widths, resolves profiles and tests scale choices. It cannot label a new scene unaided. A new reference needs its own semantic observations.

The AI seed and the contrast checks use the same image. These are consistency measurements, not independent recognition accuracy. In 24 guided line searches, 19 retained sufficient contrast and stayed within five pixels when both axes of the seeds moved by ±4 pixels. Review the main ridge, threshold, right porch post, left edge of the right window group and intermediate step. The threshold fit jumped to the strip boundary, so the elevation retains the 665-pixel visual estimate. A separate 75% resolution check found the largest positional differences at the threshold and right wall. Contrast support can reflect occluders and cast shadows.

## Scale experiment

| Main wall in studs | Mean vertex shift / wall width | Edge support | Shifted control | Collapsed profiles |
|---:|---:|---:|---:|---|
| Continuous outline | — | 64.4% | 37.4% | None |
| 32 | 0.84% | 44.2% | 33.6% | Right support |
| 40 | 0.59% | 58.5% | 34.5% | None |
| 48 | 0.65% | 54.5% | 35.8% | Right support |

Use 40 studs across the wall as a first design hypothesis. The porches extend farther. This comparison uses independent rounding to whole studs horizontally and whole plates vertically. A narrow support can disappear even on a finer grid if both edges round to the same coordinate. A builder can change its width or shift it deliberately. The skull outline loses individual vertices at every scale. Treat the skull as a separate accent.

Edge support counts projected perimeter samples with a grayscale difference of at least 25 across four pixels within three pixels of the proposed boundary. Samples are spaced roughly three pixels apart. The control averages four copies displaced by ±29 horizontally and ±37 vertically. Only sample locations valid in all five frames contribute. The check includes hidden edges and texture. It does not measure 3D resemblance or structural feasibility.

## Interface and reproduction

Use the existing project Python runtime with Pillow and NumPy.

    $runtime = Split-Path (Split-Path (Split-Path (Get-Command node).Source))
    $python = Join-Path $runtime 'python/python.exe'
    & $python -B pipeline.py interpret --source "$HOME/Downloads/rdr2_house.jpg" --view house-observations.json
    & $python -B -m unittest

The observation file binds the source by SHA-256. Guides contain two approximate pixel endpoints and a search radius. Components are ordered tuples of ID, parent, type, material, evidence category, front offset, depth and shape. Two corners form a rectangle. Longer lists form polygons. Axis references take their fitted line midpoint, with junctions for line intersections. Normalized profiles use the left wall and threshold as the origin, positive Y up, in units of visible wall width. Depths and offsets are subjective placeholders.

intent.json extends the common design brief with a review-only elevation node. The existing construction adapters reject it until roof geometry, depth, wall and porch strategies are specified. Do not price it, substitute an industrial hall or treat the projected facade as a validated model. The grid files are diagrams. No LEGO material codes, procurement, instructions or physical assembly claims are implied.
