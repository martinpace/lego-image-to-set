# Physical verification protocol

**Amber Cache v4 · Preparation complete · Physical trial deferred by owner.** No run has occurred. The owner accepted the digital instructions and procurement review for continued development. No purchase or build is planned for this design. Use the [blank test record](output/pdf/Amber-Cache-test.pdf) only if a trial is later requested. Apply this protocol to future designs with their own revision-specific records.

## 1. Freeze the test inputs

Give each trial a unique run ID. Identify the builder by initials, date, design revision, booklet version and intended use. Keep a filled copy under private/<design>/<run>/ with local notes. Retain the original blank. No external uploads, purchases or substitutions are authorized by this protocol. Use one record per attempt.

Amber Cache is a fixed-lid display model with an open bottom. Its latch is decorative. The following SHA-256 values identify the reviewed files.

- Model `build/chest-v4/chest.ldr` — `7d4c2d18084bcde078b052943ddb32be327a93d60deed892f08fc13e01068fdb`
- [Booklet](output/pdf/Amber-Cache.pdf) — `3e7e29d4decb40ef62ae38a1c131783a6d73026af38a51ac22a600856f3eb140`
- [Step audit](output/pdf/Amber-Cache-audit.csv) and [validated preview](pab-preview-20261228.csv) — match by element ID, including color. The old preview is historical evidence only.

If inputs differ, reconcile the new files before testing. Count genuine, unmodified parts against each manifest row. Separate any extras. Record condition, shortages and variant uncertainty. An incomplete kit blocks the run. Do not treat a missing delivery as a design failure.

## 2. Observe the build

Use a clean, rigid, level surface in good light. Avoid mats with studs, clamps, glue or hidden supports. Keep the front toward the builder. Ideally use a builder unfamiliar with the design. Record prior familiarity. Give the builder only the booklet. An observer can use the checklist. A solo builder should uncover the checks only after attempting each step to avoid using them as hints.

For each step, count the new parts, place them using the printed sequence and compare the result to both views. Check seating, access, orientation and whether earlier work moves. Record the first point of confusion, rework and any coaching. Ordinary self-correction using the booklet is acceptable. A necessary unprinted workaround fails that instruction even if the resulting model looks correct.

- **P** means observed and passed every check in that row.
- **F** means an observed mismatch or required workaround. Assign an issue ID.
- **B** means a prerequisite or external condition prevented the check. Record why.
- **Blank** means untested. Never infer success from a later step.

Stop on abnormal resistance, persistent bending, whitening, cracking, separation or inability to proceed as illustrated. Do not force a joint, press down on an unsupported beam center or load the roof. Record the condition before changing anything. An observer may stop a run immediately. Do not shake, drop or lift by the latch. Handling checks are limited to intended display use.

## 3. Inspect and decide

After the final step, reconcile the counted kit, remaining parts and all step totals. Inspect each side on the table. Observe for five minutes, then make three short, two-handed transfers supporting the base just above the table. Compare seams, latch alignment and beam seating before and after. Stop at first failure. These intervals are project screening choices. They establish no load rating or long-term durability.

For each issue record run, step/page, element ID, location, expected and observed behavior, assistance, severity and a local photo reference if useful. Classify as kit, instructions, geometry, support or handling. Mark a defect that prevents completion or causes detachment or damage as critical. Record cosmetic or clarity issues separately. Use extra local notes for overflow.

A run passes only if all kit rows match, all steps and final checks pass, no unprinted intervention was needed and there are no unresolved defects. Any F means failed. Otherwise any blocked or blank check means incomplete. A complete pass applies only to the tested revision and conditions. No run means untested.

## 4. Close the loop

Preserve failed runs. Correct ambiguous text in the booklet source. Correct geometry in the model generator, regenerate affected renders, inventories and instructions, and repeat reconciliation. Record old and new revisions and link the issue IDs. Retest the affected sequence from the last stable state, including later steps and handling. A partial retest can close a specific issue. Require a fresh full pass before marking a revised design physically verified. Record the run location and scope in STATUS.md without private builder details.
