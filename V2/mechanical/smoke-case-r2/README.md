# CoryDora V2 — Smoke R2 interior study

This is an editable Fusion engineering concept built around the supplied PCB STEP, not a production release. It translates the Smoke appearance study into individual manufacturable parts and shows the hidden construction. Battery, real keycaps and final knob have not been selected.

## Open these files

- `CoryDora_SMOKE_R2_assembled.f3d`: assembled model with separate named components and feature history.
- `CoryDora_SMOKE_R2_exploded.f3d`: the same parts separated for inspection. Rings are moved to the right; electronics, face and bottom remain on the left. Exploded positions are presentation positions, not assembly coordinates.
- Matching STEP files are provided for interchange.
- `01-assembled.png`, `02-face-removed.png`, `03-bottom-open.png`, `04-exploded.png`: actual Fusion viewport exports.
- `review.html`: illustrated construction walkthrough.

## Construction

Overall acrylic envelope is 86.2 × 91.2 × 21 mm, with R7 outside corners. Base is inset 0.5 mm per side. Three-millimetre rubber feet extend below it. The supplied encoder requires a tall knob; the current concept knob reaches Z29 mm, versus the face at Z6 mm. A lower knob like the appearance study requires a different/shorter encoder shaft, not simply hiding the current shaft.

| Order | Part | Z interval, mm | Role |
|---|---|---|---|
| 1 | Removable base, black acrylic | -15 to -12 | Holds PCB standoffs and battery pad; underside screws only |
| 2 | Smoked ring A | -12 to -9 | Lower cavity wall |
| 3 | Smoked ring B | -9 to -6 | Lower cavity wall |
| 4 | Smoked ring C | -6 to -3 | USB opening |
| 5 | Smoked ring D | -3 to 0 | USB opening |
| 6 | Smoked ring E | 0 to 3 | USB opening and captive hex-nut pockets |
| 7 | Satin faceplate | 3 to 6 | Switch/encoder openings and four indicator apertures |

All acrylic pieces are nominally 3 mm. Rings and top face are intended to be bonded into one upper shell. The base remains unbonded. The five ring openings are 73.6 × 78.6 mm with R4.7 corners, providing 0.7 mm lateral clearance around the 72.2 × 77.2 mm PCB. Shell bolt holes are separate from the PCB mounting holes.

The four gold parts are M2 hex nuts retained in hexagonal openings in ring E. Install before bonding the faceplate. The preceding ring supports them from below; the face closes the pockets above. Four underside M2 bolts pass through the base and wall stack into these nuts. The CAD uses simplified M2 x 18 mm bolts with 0.5 mm washers; check actual hardware tolerance, head dimensions and engagement before purchasing.

The PCB rests on four M2 female spacers, 12 mm long and 4 mm outside diameter, attached to the removable base. Simplified low-profile heads above the PCB fit beneath the faceplate. PCB screw hole spacing is 65 × 70 mm. All screw/nut threads are represented as clearance envelopes, not helical geometry.

## Battery and controls

The translucent blue body is an explicitly hypothetical 40 × 30 × 5 mm battery envelope. It is not a recommended or confirmed battery. Its bottom is Z=-11.5 mm, on a 0.5 mm insulating pad above the base; its top is Z=-6.5 mm. It occupies the lower part of the board, away from the antenna area. Real cell envelope, protection board, wiring, connector access, retention, swelling allowance and antenna clearance remain to be resolved from the selected battery.

Keycaps are cosmetic envelopes, not purchased parts or finished keycap designs. Their bottoms sit at Z9.5 mm, 3.5 mm above the faceplate at rest. Stem engagement, full key travel, 2U support, and knob attachment/set-screw access must be validated using actual hardware. Knob bore and material appearance are provisional. The model does not promise the near-seamless optical finish of the appearance render.

## Faceplate manufacturing detail

The supplied JST connector model projects two leads above Z3 mm. Two blind underside reliefs, diameter 1.8 mm and depth 0.8 mm, clear them. Their centres in PCB coordinates are X169 / Y101.125 and X169 / Y103.125; Fusion uses negative Y for those positions. These need a secondary drilling or milling operation and are deliberately absent from the top-face laser outline. Do not drill through the faceplate. Confirm the actual assembled lead heights first.

Laser DXFs are nominal millimetres, unkerfed review drawings. Actual sheet thickness, bonding allowance, adhesive process, ring alignment and perimeter finishing have not been qualified. Do not use these files as a production-ready cut package.

## Assembly / service sequence

1. Fabricate and dry-fit the rings, nut pockets and faceplate. Verify the shallow lead reliefs against the real board. Make a bonded-corner finish sample first.
2. Bond the ring stack in an alignment jig. Fit captive nuts into the upper ring, then bond the faceplate. Finish the perimeter as a unit, keeping adhesive out of nut threads and USB opening.
3. Attach PCB standoffs and the specified battery mount to the base. Fit the PCB to the standoffs, connect the battery, and verify wire clearance.
4. With keycaps and knob removed, offer the PCB/base assembly up into the shell from below. Fit the four underside shell screws with washers. Fit keycaps and knob after checking travel.
5. To remove the complete PCB/base assembly, remove keycaps and knob first, then the underside shell bolts. The PCB supports do not depend on adhesive to the smoked walls.

## Verification scope

See `verification.json` for exact solid-intersection results against all 373 bodies in the supplied PCB STEP and for archive/export status. The checks include acrylic, spacer envelopes, captive nuts, bolt/washer envelopes and provisional battery/pad against the supplied PCB and acrylic. They do not prove actual purchased hardware tolerances, assembly sweeps, bonding quality, optical light-pipe performance, key travel or battery safety/retention. No physical prototype has been tested.

Construction source is `../fusion/create_smoke_case.py`. Sketches are editable but not fully dimension-constrained. Regeneration creates a new Fusion document and replaces generated R2 deliverables; it does not modify the PCB files or the earlier R1 case.
