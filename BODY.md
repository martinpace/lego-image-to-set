# Phase 20 · Crew cab pickup

[Front view](build/composition/baaee66b0a578f41/hero.png) · [Rear view](build/composition/baaee66b0a578f41/rear.png) · [CAD](build/composition/baaee66b0a578f41/model.ldr) · [Assembly review](build/composition/baaee66b0a578f41/assembly.pdf) · [Package](build/composition/baaee66b0a578f41/draft.zip)

The unchanged [Phase 19 brief](pickup19.json) now compiles. This is a development regression. All 226 archived baseline files still match their original hashes.

## How the body is selected

The assisted wheel regions give front and rear tire diameters of 617 and 444 pixels. Using their arithmetic and geometric means as alternative scale estimates gives 22.41 and 22.71 studs of axle spacing. The compiler rejects a disagreement above two studs and ranks even spans from 14 through 30 against the midpoint. Both estimates favor 22 studs here. They share a projection assumption and cannot establish true dimensions.

The 32 by 14 stud main body excludes bumper projections and side trim. Axles sit at stations 5 and 27. The long hood occupies the first 10 studs, the enclosed cab the next 14 and the cargo section the final eight. The cab takes the remaining length after hood and bed allocation. The open floor measures 10 by 6 studs. Its finish, rear lamps and hidden side are inferred.

The [annotations](pickup19-scene.json) drive the cargo, crew and step defaults. Paint, width, window count and aerial count come from the brief. An eight-stud bed is a default, not a measured reconstruction. Set vehicle options `bed`, `rows`, `boards`, `arches`, `hood` and `windows` to explore alternatives. Cab rows describe exterior door positions. There are no seats, opening doors or operable tailgate. The studded roof, straight arch trim, round lights and boxy bumpers simplify the reference. Branding and plate text are omitted.

## Engineering review

The [report](build/composition/baaee66b0a578f41/report.json) records 543 placements in 41 variants and 67 assembly groups. The connected 515-piece shell has 75 partial supports and 20 single contacts. Static screening and 539 insertion moves found no crossings. Both deliberately blocked controls triggered. Rotation still flagged 64 shaft-to-bearing pair-angle samples. Physical fit, rolling, stability and build sequence remain unverified.

The [supply table](build/composition/baaee66b0a578f41/supply.csv) has snapshot prices for 98 pieces totaling $22.62. Another 99 have historical evidence only and 346 lack positive coverage. Full cost and availability remain unknown.

The 197-test suite includes byte comparisons for the military truck, GT, convertible and APC V2. [Body tests](test_body.py) check feature removal, rejected layouts, cargo space, handles, steps, package hashes and inventory. Fifteen length and width combinations passed the stud support screen. Only the selected pickup received the full mesh and booklet review.

## Local replay

```powershell
python pipeline.py compose --source pickup19.json
python -m unittest discover
```
