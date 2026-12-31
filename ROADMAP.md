# Roadmap

## Current direction

[Phase 22](PROPORTIONS.md) resolves the single-cab regression. Phase 23 should freeze the optimizer and test a new near-side pickup with a different bed-to-cab ratio. Record proportions before generation, compare defaults against an assisted control, test tire-bound sensitivity and retain six previous CAD regressions.

[Phase 21](PHASE21.md) exposed independent sizing decisions. Phase 22 should jointly select wheelbase, overhang, hood, cab and bed within measured uncertainty. Encode window and door counts explicitly. Require the long-bed proportions and compare both unchanged Phase 21 inputs while retaining five earlier CAD regressions.

[Phase 20](BODY.md) adds longer chassis, cab and cargo sections. Phase 21 should freeze the compiler and test a different unseen pickup, ideally a single cab with a long bed. Record visible proportions and required features before running. Compare automatic defaults with annotated dimensions separately and retain five CAD regressions.

[Phase 19](PHASE19.md) exposed wheelbase and body limits. For Phase 20 use the pickup to develop perspective-aware axle spacing, separate cab and bed lengths, two-row doors and running boards. Test feature removal, wheel clearance, assembly access and all four earlier CAD models before another frozen benchmark.

[Phase 18](SYNTHESIS.md) adds assisted vehicle synthesis. For Phase 19 freeze the compiler and test another unseen utility vehicle with a different wheelbase and roof profile. Record predictions before rendering, score silhouette and missing details independently, and preserve all four CAD regressions. Keep axle fit as a separate release gate.

[Phase 17](PHASE17.md) exposed a missing utility body, scale assumptions tied to sports cars and a mandatory cast. Prioritize a vehicle-only path with interchangeable wheel, chassis, cabin and roof assemblies. Require feature-change tests against the truck before another independent image benchmark.

[Phase 16](GT-GRID.md) adds a bounded oblique GT branch. Next, test a frozen build against a new oblique reference and score visible feature matches separately from recipe execution. Track automatic feature extraction, figure scale, true contact poses and procurement-compatible markings as unresolved work.

[Phase 15](PHASE15.md) isolated camera, body selection and placement limitations. Phase 16 should integrate oblique calibration, explicit body and aero choices, far-side placement and visible failure for unsupported features. Treat the race-car image as a development regression from now on.

[Phase 14](ROADSIDE.md) integrated side-profile vehicle generation and loose character poses. Next, freeze the updated compiler and evaluate a different side-view vehicle and group from a new photograph. Record any unsupported poses before making changes. Track reliable character support and richer contact constraints separately.

[Phase 13](PHASE13.md) established a negative benchmark. Phase 14 should reject unsupported required poses, remove house-specific calibration and anchor assumptions, integrate a vehicle recipe with side-view wheel fitting and explicit exterior seating or leaning interfaces. Reuse friends and car as a regression case. Reserve a fresh image for the next independent transfer test.

[Phase 12](COMPOSITION.md) implements a bounded composition compiler for minifigure gatherings. Next, freeze the compiler for Phase 13 and test an independently annotated new photograph. Report unsupported subjects and changes needed before broadening the recipe library. Preserve the Phase 11 hash check, Phase 12 comparison and all mechanical and procurement holds.

[Phase 11](GENERALIZATION.md) exposed the family boundary at the unified validator. Prioritize Phase 12 compositional generation. Replace hardcoded scene layouts with reusable object recipes, explicit seating and support interfaces, and constraints for proximity, orientation and scale. Use the backyard as a regression case. Require a second unseen gathering to compile from an annotated brief without new Python before claiming transfer. Carry forward all fit, supply and approval holds.

[Phase 10](PRODUCTION.md) connects pinned concepts, sequenced CAD, mesh path tests, instruction PDFs and reconciled supply records for two provisional benchmarks. Next, run Phase 11 as an unseen-input end-to-end evaluation. Freeze the comparison criteria before adapting family-specific rules. Record manual interpretation and unsupported construction cases. Include mechanical regression fixtures for bearing and pin contact classification, tire mounting and support verification. Keep both existing drafts on hold until the joint evidence is resolved.

[Phase 9](CREATIVE.md) compares real CAD variants under three camera assumptions per reference. Next, Phase 10 should connect owner-selected concepts to production drafts. Bind each decision to its exact model, resolve coupe axle insertion and ranch module placement, then regenerate sequence, illustrations and reconciled inventories from that revision. Keep unresolved fit, physical validation and live supply visible. Until selection, use clearly marked test fixtures. Continue with an unseen-input end-to-end benchmark after production integration.

[Phase 8](PARTS.md) implemented within bounded rectangular assemblies and two explicit glazing and lamp rules. Phase 9 should compare reference-aligned views, silhouettes, visible seams and material tradeoffs across the ranch and coupe directions. Show creative alternatives for selection. Carry forward the unverified sourcing, handling and motion limits.

[Phase 7 integration](UNIFIED.md) now carries two assisted families from one brief through revision comparison, CAD rendering, inventory, supply checks and assembly drafts. Next, prioritize Phase 8 parts and construction intelligence. Replace family-specific substitutions with shared assembly interfaces, compare actual availability and rerun geometry checks for new placements. Then extend concept review, production instructions and unseen-input testing. Earlier directions below are historical.

[Cross-vehicle transfer](COUPE.md) now covers a low two-seat coupe with smaller tires, through-shaft screening and a glazed cabin. Next, refactor the two body families into interchangeable assemblies with explicit hardpoints for wheel decks, glazing, seats and roof. Test substitutions against both references with part/color evidence and matched-view silhouette measurements. Preserve the rolling and physical validation limits.

[Wheel systems](WHEELS.md) now compare independent and shared shafts on the APC. Next, test transfer on a shorter vehicle with a different rim and tire family. Generalize the cabin opening and bearing-to-hub spacing before expanding to steering. Retain explicit supply gaps and separate static checks from rolling evidence.

[APC V2](APC_V2.md) adds a four-stud lift-off roof, seated fit probes, matched revision views and bearing facet analysis. Next, evaluate a second wheel mounting system against these same checks, then test transfer to a differently proportioned vehicle. Keep rolling claims open until independently supported.

The [scene design philosophy](VISION.md) is adopted. Phases 1 through 6 have assisted benchmarks. [Closed-loop refinement](REFINEMENT.md) improved the ranch scores. [Connector studies](MECHANICS.md) led to the [APC study](VEHICLE.md). Extend matched-view review to vehicles and resolve axle contact uncertainty before making rolling claims.

| Phase | Evidence needed to move forward |
| --- | --- |
| 1. Interpret a mixed scene | [Ranch benchmark implemented](SCENE.md). Compare 16 records across three scopes. Semantic observations and placement hypotheses are supplied by an assistant or designer. |
| 2. Match characters and animals | [Curated matching implemented](MATCHING.md). Ranch horse, tack, separate human portrait and synthetic tool tests. Rejections cover missing anatomy and incompatible interfaces. Fit and current sourcing remain open. |
| 3. Build props and surroundings | [Ranch vignette](ASSEMBLY.md) implemented with removable terrain plates, repeated props, nominal attachment and approach checks. Detailed mechanical fit remains open. |
| 4. Coordinate scale and resources | [48 ranch alternatives](RESOURCES.md) compared across scales, depths and detail allocations. Incomplete cost evidence blocks dollar selection. |
| 5. Measure visual fidelity | [Three ranch studies](FIDELITY.md) evaluated across three camera assumptions. Upper profile, landmarks, prop visibility and palette measured. Human recognition and structural changes remain open. |
| 6. Add vehicles and mechanisms | Northern Faction APC benchmark implemented with three chassis lengths, a seated clearance gauge, paired bearings and swept tire checks. Axle retention and free motion remain physically unverified. |
| 7. Integrate concept review and engineering | [Two benchmarks implemented](UNIFIED.md). Horse removal and paint substitution propagate through draft outputs. Creative selection pending. |
| 8. Parts and construction intelligence | [Shared assembly solver and catalog](PARTS.md) implemented on two families. Three control studies screened. Specialized substitutions remain curated. |
| 9. Concept and fidelity review | Compare creative directions, measured silhouette and fit against references. |
| 10. Production integration | Verify assembly sequences and ordering evidence from a selected revision. |
| 11. Test transfer | Use unseen screenshots, photographs and drawings. Record missed and invented subjects, manual corrections, unsupported parts and engineering failures. |
| 12. Physical validation | Deferred until an owner-selected build. |

Physical verification remains deferred until the owner selects a set for a real build. Use the [existing protocol](PHYSICAL-VERIFICATION.md) then. No phase grants permission for external transfers or purchases.

## Milestone history

Earlier next steps below record priorities at the time of each study. The sequence above governs new work.

0. Foundation complete. Revisit sources at adoption.
1. Complete. The 20-piece baseline passed LeoCAD review and inventory reconciliation. See STATUS.md.
2. Complete. See CHEST.md for four digital revisions, CAD checks and remaining physical risks.
3. Element mapping, US listing review, pricing and template checks complete. See PROCUREMENT.md. One approved CSV preview matched every quantity and price. No further upload authorized.
4. Complete. Generated a 16-page Amber Cache PDF with LeoCAD and bundled Python. Printed step inventories reconcile to the model, manifest and preview. Physical trial deferred.
5. Protocol and checklist prepared. Amber Cache remains physically untested by owner choice. Apply the protocol when a future design is selected for physical assembly. Purchases require explicit approval.
6. First reusable release complete. Shared pipeline tested on tower, chest and Brenodi barracks. Next expand evidence and part coverage, test another architectural reference, improve span and stability heuristics and benchmark visual fidelity. Defer external tooling until independently approved.

7. Brenodi v2 digital study complete. Before any physical release, review the entry and roof bearings, obtain current element mappings and check for access problems during foundation assembly. Keep the trial deferred and obtain explicit approval for any upload or purchase.

8. V3 complete as a digital study. Prioritize resolving the 44 outstanding catalog mappings and screening the glazing quantities before considering a physical release. Future engineering work could generalize side connectors to additional directions and test clearance with detailed geometry.

9. Procurement study and expanded geometry screen complete for 03 and 03P. See BARRACKS-3P.md. Next prioritize reducing the 31 partial bearings with staggered roof support and compare cost, seam placement and span before issuing a candidate-specific booklet. Recheck listing quantities separately if ever preparing to buy. Any upload or purchase needs fresh approval.

10. 03PS reinforcement and booklet complete. Remaining digital work could target the four vestibule plates and lintel load paths while preserving the doorway. See BARRACKS-3PS.md.

11. Shared span and bounded support search implemented. Next evaluate deck seam placement and assembly access alongside price. Automatic and manual studies each have 308 unsupported positions despite different partial counts. Preserve manual 03PS instructions.

12. Bounded deck redesign, seam scoring and grip screening implemented. Before a revised booklet, review the 110-step 03PS candidate, especially vestibule support and assembly access. Keep original study and booklet separate.

13. Calibrated hall family implemented and tested on one real reference plus synthetic profiles. Next benchmark another building with a different facade and roof, characterize sensitivity to plane selection and add explicit uncertain-feature review before increasing template coverage.

14. Radial benchmark complete. Next test window recognition on a real glazed facade and measure roof classification independently of annotated roof types. Keep template assumptions explicit.

15. Refinery V2 digital release complete. For a future iteration, focus on the 87 loose foundation pieces, four crown bearings and handling support for the pipe bridges. Keep the current release intact.


Refinery V3 complete. Next investigate preassembled separator modules to reduce loose columns while preserving curved edges, then verify the four new US sourcing lines. No upload authorized.


Refinery V3P complete. Next benchmark the cost and unsupported spans of alternative core layouts under the same exterior and modular docking constraints. Preserve the 4-stud bridge limit and compare against the 46 partial bearings.


Interior identification and cost search implemented. Next compare coordinated changes across multiple courses with explicit lateral brace and load-path checks. Keep V3P as the reference.


Design representation and requirements-driven generation implemented for halls, joined halls and four-wing towers. Next test interpretation on an unfamiliar real screenshot, record feature uncertainty and compare predicted geometry with the reference before adding new families. The synthetic depot only tests composition. Continue to defer structural optimization unless an actual design requires it.


Ranch house visual interpretation benchmark complete. Next develop reusable construction strategies for pitched roofs, timber walls, windows and porch assemblies. Compare depth hypotheses and preserve the entrance silhouette before detailed engineering.


Timber construction implemented. Next compare front projection against the supplied photo, then refine the porch openness, siding and structural load over the entry. Prioritize visual and structural decisions before a procurement or booklet release.
