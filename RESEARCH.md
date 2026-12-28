# Technology review · 2026-12-28

Documentation review only. Links describe upstream capabilities. No third-party project was downloaded or run. Recheck release, provenance, terms and bundled asset licenses before adoption.

## Geometry and viewing

- [LDraw specification](https://library.ldraw.org/documentation/ldraw-file-format/ldraw-file-format-specification) defines text references, transforms and STEP boundaries. Use 20 units per stud, 24 per brick and 8 per plate with Y down. [MPD](https://wiki.ldraw.org/wiki/Multi-Part_Document) packages reusable submodels. Mature interchange, with no guarantee that transformed surfaces form legal joints. Reject unknown constructs until supported.
- [Official 3001.dat](https://library.ldraw.org/parts/3436) shows a centered 80 by 40 body extending from Y=0 to 24 and CC BY 4.0 notice. [LDraw colors](https://library.ldraw.org/documentation/quick-reference-guides/colour-definition-reference) give red 4 and white 15. [LEGO inventory p.45](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4559011.pdf#page=45) documents red 300121 and white 300101 as 2×4 bricks. Historical family evidence only. Exact underside variant and current order mapping remain open. Reference files by name, avoid redistributing geometry, and retain attribution/license records if assets are used.
- [LeoCAD](https://github.com/leozide/leocad) is GPLv2, with a documented [CLI](https://www.leocad.org/docs/cli.html) for images and exports. Best first independent viewer. Pin library, camera, dimensions, shading and background because defaults can depend on preferences. Verify installed version and offline behavior before batch use.
- BrickLink Studio supports [LDraw import](https://studiohelp.bricklink.com/hc/en-us/articles/6502277722647-Import-formats), [stability review](https://studiohelp.bricklink.com/hc/en-us/articles/6501498505111-Stability-check), [Eyesight rendering](https://studiohelp.bricklink.com/hc/en-us/articles/5705001957399-Render) and [Instruction Maker](https://studiohelp.bricklink.com/hc/en-us/articles/5626403887511-Introduction-to-instructions-maker). Strong integrated GUI fallback. Treat as proprietary and interactive. No supported end-to-end headless interface established. Compare imported part variants, colors and steps before trusting output. Stability warnings need human review.
- [ImportLDraw](https://github.com/TobyLobster/ImportLDraw) (GPL-2.0) plus Blender offers scripted lighting and camera control later. Test importer compatibility, material fidelity, missing parts and scale against the viewer first. Additional runtime and add-on trust burden.

## Procurement

- [Rebrickable API](https://rebrickable.com/api/v3/docs/) directs bulk use to [CSV downloads](https://rebrickable.com/downloads/) and excludes pricing. Prefer dated offline joins on parts, colors, set inventories and elements before considering keyed lookups. Confirm current reuse and redistribution rights before acquisition. No dataset bundled. Missing inventory evidence leaves manufacture unknown.
- [BrickLink API](https://static.bricklink.com/alpha/default/api_wiki.html) offers catalog, color and marketplace price data with OAuth credentials and IP registration. Defer given access requirements, service terms and different market. Neither external catalog proves LEGO stock.
- [US Pick a Brick](https://www.lego.com/en-us/pick-and-build/pick-a-brick) advertises upload of up to 200 distinct pieces with numbers and quantities. No supported public stock API established in this review. Verify the live template, identifier semantics, limits and rejected rows before claiming compatibility. Aggregate duplicates before splitting lists. Manual dated review first. No scraping, uploads, cart edits or orders in this experiment.

## Instructions and automation candidates

- [LPub3D](https://github.com/trevorsandy/lpub3d) (GPLv3) is an established LDraw layout editor. Pilot local PDF production from explicit steps. Verify console flags, renderer dependencies, callouts and pagination on the approved build. [BrickStep](https://brickstep.net/) advertises automatic subdivision, stepping and page arrangement. Hosted upload, retention, service rights, cost and accuracy unresolved. Defer.
- [BrickBuilderMCP](https://github.com/jonx/BrickBuilderMCP) (MIT) advertises LDraw placement, bonding and overlap checks. Strongest candidate for a later comparison against adversarial fixtures. Verify supported joints, catalog licenses, filesystem access and false negatives before integration.
- [brick-mcp](https://github.com/datakurre/brick-mcp) advertises Studio and LDraw editing, inventories and step inspection. Test round-trip loss on disposable copies only. [TheLeveler](https://github.com/JakeyoloxD/TheLeveler) advertises textured mesh voxelization, packing, LDraw steps and BrickLink output. Requires 3D input and can lose thin features or produce weak seams. Reuse rights for both unresolved. Treat all three as experimental pending code, maintenance and reproducibility review.
- For a single screenshot, annotate silhouette and landmark ratios, then choose depth explicitly. Additional views reduce ambiguity. Start with hand-authored modules and bounded integer placement. Evaluate constraint solvers only when measured packing or cost problems warrant them. Greedy layer order works for the fixture. General sequencing needs insertion-path tests, temporary support checks and human readability review.

## Barracks catalog review · 2026-12-28

See catalog-history.csv for public BrickLink known-color references for the 24 benchmark rows. The 3068 family includes the 3068b tile representation. For example, [3298](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3298) supports both gray shades and [3006](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3006) has much broader historical use in black than dark bluish gray. These are family-level signals only. Local bundled library files supplied the geometry and slope origin.

## Revision 2

The catalog-history.csv additions cover additional color and shape pairs reviewed on 2026-12-28, including [45 degree slopes](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3039), [two-sided grooved bricks](https://www.bricklink.com/v2/catalog/catalogitem.page?P=2877) and [grille tiles](https://www.bricklink.com/v2/catalog/catalogitem.page?P=2412b). Checked the installed LDraw geometry for the slope high-row offset and the different grille faces. No external part files imported.

## Brenodi 03 · 2026-12-28

The local LeoCAD library supplied 11211, 30414, 99781, 92280, clip8 and 30374 coordinates. BrickLink historical color checks are in catalog-history.csv, including [brackets](https://www.bricklink.com/v2/catalog/catalogitem.page?P=99781), [clips](https://www.bricklink.com/v2/catalog/catalogitem.page?P=92280), [bars](https://www.bricklink.com/v2/catalog/catalogitem.page?P=30374) and [glazing tiles](https://www.bricklink.com/v2/catalog/catalogitem.page?P=3069). Family presence alone cannot establish exact variant availability or fit.
