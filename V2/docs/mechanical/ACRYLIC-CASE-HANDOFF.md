# Acrylic case handoff — 2026-09-30

User requested a CoryDora V2 case cut from preferably 3 mm acrylic, using attached Work Louder-style rounded/exposed-PCB references, specifically in Fusion 360. User confirmed a battery must be included and will supply dimensions; dimensions have not yet arrived.

## Completed

- Imported existing `CoryDora_V2.step` into Fusion via its native Python API, launched through Scripts and Add-Ins.
- Measured 373 STEP bodies; measurements at `mechanical/fusion/step-inspection.json`.
- Built a provisional five-layer, 88.2 × 93.2 × 15 mm acrylic surround with R9 outside corners, 0.7 mm PCB clearance, four separate case fasteners, 14 mm open USB mouth and 9 mm M2 standoff references.
- Saved F3D, STEP, five DXFs, Fusion viewport image and verification report under `mechanical/acrylic-case-r1/`.
- Exact boolean intersection check: zero acrylic/STEP collisions. DXF units are mm; base has 8 holes, other sheets 4 each.
- Files are review-only pending battery integration and physical verification. No PCB source edits, commits or remote changes made by this task. Working tree already contains unrelated modifications.

## Resume

1. Obtain battery dimensions/model, including protection board and wire exit. Add battery, insulation and retention; set final cavity depth in 3 mm increments.
2. Check battery keepout under nRF antenna and real solder-joint clearances, USB plug and keycaps/knob.
3. Update model and rerun boolean checks including hardware and battery. Then regenerate drawings and assembly documentation.
4. `mechanical/fusion/create_case.py` builds a new document with the imported STEP and case. The registered `CoryDoraInspect` script currently launches this builder. Each run creates a fresh document and overwrites only the generated R1 output package.
5. An earlier erroneous filled-centre build remains in an unsaved Fusion tab; the final saved R1 F3D and later Fusion tab contain the corrected surround. Do not use the earlier tab. `verification.json` for the corrected package has an empty interferences list.

Fusion app path observed: `/Users/balubabu/Library/Application Support/Autodesk/webdeploy/production/3b43ec78d72add6e53632c3a56d2981bc5441d8b/Autodesk Fusion.app`. Native Shift+S opens Scripts and Add-Ins. Occasional CUA user-changed errors require a fresh state read. No screenshot/input workaround used.

## Smoke R2 interior study — 2026-10-01

User rejected the earlier three appearance directions, then explored a smoked-acrylic concept and requested actual CAD to understand its interior. Built `mechanical/fusion/create_smoke_case.py` through Fusion's native scripting API. The registered CoryDoraInspect launcher now runs this Smoke builder; R1 builder remains intact.

Final R2 outputs are in `mechanical/smoke-case-r2/`: assembled and exploded F3D/STEP, seven provisional laser DXFs, four actual Fusion screenshots, `review.html`, construction README and verification report. The current latest Fusion document is the exploded presentation. Earlier open draft documents should not be used instead of the saved files.

R2 geometry: 86.2 × 91.2 × 21 mm acrylic envelope; base Z-15..-12, five rings Z-12..3, top Z3..6. M2 x12 spacers support the PCB from base; separate long perimeter screws terminate at four captured nuts in the upper ring. Battery envelope is deliberately hypothetical 40×30×5 with 0.5mm pad; user's real battery dimensions still missing. Keycaps/knob are appearance envelopes; shaft is preserved from supplied STEP, so knob is taller than the appearance study.

One initial face/JST lead collision was resolved with two blind underside Ø1.8 ×0.8mm reliefs. These require a secondary operation and are not in laser outline. Final verification.json reports no tested collisions; both assembled/exploded F3D and STEP exports succeeded. Physical fit, actual keycap travel/attachment, battery retention/wiring, optical LED arrangement and acrylic bonding/finishing remain unverified. No PCB edits or commits made.
