# V2 PCB placement — in progress

Branch: feat/corydora-v2. Schematic baseline: 34770da. No routing has been added.

## Required geometry

- Board bounds: X=100–172.2 mm, Y=50–127.2 mm; finished size 72.2 × 77.2 mm.
- Target corners: R4 mm. Current outline is still rectangular: the MCP outline tool accepted the radius argument but emitted straight corners. Native KiCad filleting remains required.
- M2 mounting holes: (103.6,53.6), (168.6,53.6), (103.6,123.6), (168.6,123.6).
- USB J4: bottom, origin (136.1,54.34), angle 0. Footprint PCB-edge guide lies at Y=50; port center is X=136.1, the exact board midpoint.
- D1 existing charge/status indicator: bottom, near right edge, (169.3,61), angle 90. User referred to it as the power LED; circuitry was not changed.
- Battery J7: bottom, (169,117.8), angle 90, inward-facing entry.

## Target top control centers (not yet placed)

| Ref | Function | X mm | Y mm |
| --- | --- | --- | --- |
| SW1 | Chat | 115.6 | 73.55 |
| SW2 | Code | 134.65 | 73.55 |
| SW3 | Edit | 115.6 | 92.6 |
| SW4 | Run | 134.65 | 92.6 |
| SW5 | Talk, 2U keycap | 125.125 | 111.65 |
| SW6 | Accept | 156.6 | 92.6 |
| SW7 | Reject | 156.6 | 111.65 |
| SW8 | Dial shaft center | 156.6 | 73.55 |
| D2 | Status 1 | 112.77 | 58.5 |
| D3 | Status 2 | 128.35 | 58.5 |
| D4 | Status 3 | 143.94 | 58.5 |
| D5 | Status 4 | 159.43 | 58.5 |

At final F.Cu angle 0, SW8 footprint origin must be shaft center minus (7.5,2.5), i.e. (149.1,71.05). Do not mistake encoder pad A for shaft center.

Top controls are currently staged outside the board at X≈210–285, Y≈60–110, **still on B.Cu** after a native flip attempt failed because computer control became locked. Flip SW1–SW8 and D2–D5 to F.Cu, then place at target coordinates. Maintain all existing schematic associations and pad nets.

## Completed underside pass

All other components are placed on B.Cu. U2 is at (123.5,68), angle 180, with antenna toward the top edge. Verify and mark the antenna copper/metal exclusion area before routing; do not run traces or copper under the antenna. Support parts cluster near the top edge. Test pads run along the lower edge. Consult the live board for final passive coordinates.

Clearance pass after adjusting C1, R11/R12 and R16/R17: **no courtyard overlaps or copper-clearance errors**. Remaining DRC at this intermediate stage: 23 silkscreen violations, 2 library-footprint mismatch warnings, and 112 unconnected items. This is not a fabrication-ready board.

Reference branch fix/v2-schematic-review was inspected using its component position export; it uses older parts and therefore is only a placement reference.

## Remaining work

1. Restore native computer control. Tool repeatedly reports “The Mac is locked and automatic unlock could not unlock it.” User replied “its open”, but tool still returns the error. A second concise unlock request is pending.
2. Flip and place the 12 top control footprints, checking switch THT holes against underside components.
3. Fillet the four Edge.Cuts corners to R4 mm in native KiCad; verify exact outer dimensions.
4. Add 2U keycap/stabilizer clearance guidance. KS-33 2U mechanical stabilizer compatibility needs to be checked before adding any physical stabilizer holes.
5. Define antenna keepout; clean exposed-side silkscreen and readable underside references.
6. Run DRC, visually inspect both sides and render 3D if models permit.
7. Save and report placement completion accurately; routing remains separate unless user requests it.

User requested a board image after every layout stage. Images already shared: 01-bottom-placement.png and 02-bottom-clearance.png. Continue sharing actual board exports after subsequent stages.

Tooling notes: /tmp/corydora_layout_mcp.py is a stdio client for the installed Konnect MCP. KiCad is open through the project manager, socket /tmp/kicad/api.sock. The current PCB is under org.kicad.kicad, not the standalone pcbnew app. Native standalone import failed to load project libraries; project-manager F8 successfully imported all 55 footprints.

## Resume checkpoint
Native UI successfully flipped SW1 to F.Cu; MCP placed it at (115.6, 73.55), angle 0, and saved. Remaining 11 controls still staged on B.Cu. Native Get and Move Footprint (T), reference entry, F during move, click, Escape works for flipping; coordinate selection did not work reliably. Computer control then reported locked Mac again. A Get and Move Footprint dialog may remain open for SW2; inspect before continuing. No routing added. Latest partial top export: 03-first-top-control.png.

## Front placement completed
All 12 top controls now F.Cu, angle 0, at the planned final coordinates. SW8 origin (149.1,71.05) gives shaft (156.6,73.55). C1 moved to (153.4,69.5), angle 0, B.Cu to clear the encoder upper mounting tab. Latest DRC /tmp/top-drc2.json: no copper clearance, PTH courtyard or solder mask bridge violations; 10 silk-over-copper, 7 silk-edge, 6 silk-overlap, 2 library mismatch warnings; 112 unrouted connections. Images 04-top-controls.png and 05-encoder-clearance.png shared.
Native keyboard workflow that works: T, enter reference, Return, F, Return (places at cursor), Escape, save. Refresh AX after T. Mouse-coordinate actions on PCB canvas fail with windowNotFoundAtPosition, even after CUA reset and window zoom; AX-index actions and keyboard still work. Preferences coordinate clicks work. No changes to preferences saved. Four Edge.Cuts lines currently selected using selection filter Graphics only + Cmd+A; must restore All items when done. Outline remains rectangular: corner rounding, antenna rule area, silkscreen cleanup and 2U mechanical documentation remain. PCB window was toggled smaller via native zoom during troubleshooting. No routing or commit performed.

## Rounded outline and JST rotation
Applied native Fillet Lines radius 4 mm to all four outline edges: four arcs and four lines, bounds unchanged (100,50)–(172.2,127.2). J7 rotated 180 degrees from previous orientation, now B.Cu 270 degrees at (164.8,114.8), moved inward to clear board edge and H4 courtyard. DRC /tmp/rounded-drc.json has no outline, copper clearance, courtyard, or mask bridge errors; existing silk/library warnings and 112 unrouted connections remain. Final stage image 08-rounded-jst.png. Native workaround: click standard-window AX index with mouseButton right opens selected-item context menu reliably; choose Shape Modification / Fillet Lines, then Cancel the residual context menu through its exposed secondary action to reveal radius dialog.

## JST inward correction
Corrected J7 cable opening to face board center: B.Cu 90 degrees at (169,114.8). Prior 270-degree orientation faced outward. Latest image 09-jst-facing-center.png. DRC /tmp/jst-center-drc.json: unchanged 23 silk and 2 library warnings, 112 unrouted; no clearance/courtyard/outline violations.

J7 moved up into Accept/Reject gap: (169,103.125), B.Cu 90 degrees, opening inward. Saved; DRC /tmp/jst-gap-drc.json unchanged, no clearance/courtyard errors. Image 10-jst-between-switches.png.


## Routing checkpoint — 2026-09-09

Current branch: `feat/corydora-v2`. Board saved; no commit made.
All signal and power nets routed; two GND zones filled with antenna exclusion notch x105..128.5, y50..52.8. No copper keepout rule area exists in the PCB: preserve this exclusion during subsequent edits. The routing exchange file used the same antenna exclusion on both copper layers.
USB main pair hand-routed on F.Cu, 0.25 mm traces, approximately 0.25 mm gap along the long parallel sections; connector/ESD fan-out completed separately. Actual 90-ohm impedance has NOT been calculated or validated against a fabrication stackup; USB timing/impedance and ESD fan-out still need engineering review before fabrication sign-off.
Remaining nets initially routed with local Freerouting through native KiCad DSN export/SES import, then corrected through Konnect MCP. Power defaults 0.5 mm, with 0.2 mm necks and some longer constrained sections; inspect actual current paths before manufacturing. Long GND tracks replaced by planes. Added four 0.3 mm drill / 0.6 mm diameter thermal vias inside U1 pad 17 and ground stitching vias. Bottom SMD pads connect solidly to ground; PTH thermal reliefs retained. Top uses 0.25 mm thermal gap and spokes.
Final KiCad DRC with all-track-errors and schematic parity: 0 errors, 0 unconnected items, 0 schematic parity issues, 25 warnings (10 silk-over-copper, 7 silk-edge-clearance, 6 silk-overlap, 2 library-footprint mismatch U1/J4). Existing project ignored checks include missing courtyard, track endpoint not centered on via, tuning profile geometry, footprint filters and footprint type mismatch. Report: `routing-drc.json`.
Photos: `11-usb-pair.png`, `12-routing-pass.png`, `13-routed-front.png`, `14-routed-back.png`.
Tools: `/tmp/corydora_layout_mcp.py` sends legitimate stdio MCP calls to installed Konnect. It now loads integration too. `autoroute` MCP returns unavailable on KiCad 10 (no CLI DSN export/import); use native menus. `add_zone` writes zones to disk with old-style net fields; a subsequent IPC save overwrites these unless the PCB is reloaded first using native File > Revert. Reload then native fill resolves the GND net names. Native Tools > Zone Manager edits thermal settings reliably. `delete_trace` handles via UUIDs too. No direct KiCad source-file edits were used.


## Saved layout state — 2026-09-09

The four LED silkscreen rectangles were added for review and then removed at the maintainer’s request. `16-led-rectangles-removed.png` shows the current front view; `15-led-outlines.png` and `led-indicator-outlines.svg` are superseded design experiments. Routing is unchanged. Fresh pre-commit DRC with schematic parity and all-track-errors reports zero errors, zero unconnected items, zero schematic parity issues, and the existing 25 silkscreen/library warnings. The fabrication review limitations in the routing checkpoint still apply.


## Folder cleanup — 2026-09-09

Project files remain directly in `V2/`. Libraries moved to `V2/libraries/ISC/` and `V2/libraries/MX_V2/`; active project tables retain the same library nicknames and use relative `${KIPRJMOD}/libraries/...` paths. The switch submodule commit is unchanged. All 184 symbol/footprint files and the three design files were verified byte-identical after the move. The obsolete `electronics/` scaffold and its inactive library table were removed, as were README-only fabrication subfolders. KiCad validation remains at 0 ERC errors / 7 warnings and 0 DRC errors / 25 warnings, with zero unrouted connections or schematic parity issues. Historical paths above describe earlier checkpoints.


## Module STEP attachment — pending library save

The supplied `ISC_NRF52840_A 2.step` was copied to `V2/libraries/ISC/ISC_NRF52840_A.step`. U2 on the PCB now references `${KIPRJMOD}/libraries/ISC/ISC_NRF52840_A.step`, with the existing unit scale, zero rotation, and 0.9 mm Z offset. Native top and side previews showed the model aligned with the pads and seated on the PCB. The saved PCB diff changes only the model path.

The library footprint still has its old Windows model path. Native Edit Library Footprint opened it but reported a read-only library, possibly because the running editor cached the paths from before the folder cleanup. The Mac locked before the library update could be completed. Next: unlock, ensure the editor uses the current project library directory, set the same model path in the library footprint, save through native KiCad, and verify. No commit made.


## Missing model work — paused for Mac unlock

Missing assembled-body models: SW1–SW7 (KS-33), SW8 (encoder), J4 (USB-C), U1 (BQ24075). All other assigned STEP files resolve under /Applications/KiCad.app/Contents/SharedSupport/3dmodels, including the newly attached U2. Candidate downloads and sources are in libraries/3dmodels/README.md. No new models from this batch attached yet.

The nRF library model path was updated in native Footprint Editor memory. Saving showed the editor still caches the old electronics/libraries path. Declined recreating the old folder. Started File > Export > Footprint to libraries/ISC/ISC-nRF52840-MODULE-F.kicad_mod. Native Save dialog was navigated to the new folder, but the Mac locked before Save/Replace. Finish that export and verify, then attach the downloaded models via native footprint properties without replacing pads or routing. The PCB editor had user unsaved changes at the start of this batch: preserve them.


### Resume: nRF exported, USB assigned, SW1 dialog pending

Native export to libraries/ISC/ISC-nRF52840-MODULE-F.kicad_mod completed with replacement confirmation; inspect normalized geometry before completion. J4 model assigned to `${KIPRJMOD}/libraries/3dmodels/USB_C_Receptacle_Palconn_UTC16-G.step`, unit scale and zero transform. Top preview aligns pads and shield slots. SW1 now has `${KIPRJMOD}/libraries/3dmodels/ks33.step` in its open Footprint Properties dialog; unit scale, zero transform. The dialog has NOT been accepted yet: Mac locked again during side-view check. SW2–SW7, SW8 and U1 still pending. Board was saved at the start of this resume, before J4 assignment; save again after accepting SW1 to preserve both model changes. No routing edits intentionally made.


### Model attachment completed

All seven KS-33 switches, encoder SW8, USB-C J4, and charger U1 now have saved local STEP model references. Native front and underside board previews inspected. Charger model is a representative TI RGT0016C package; exposed-pad variant differs (see libraries/3dmodels/README.md). All assigned models resolve. PCB diff contains only model associations; copper, placements and pads unchanged. ISC library native export preserved all 55 pads and seven outline lines; it updated serialization and removed the empty Footprint field. DRC: 0 errors, 25 existing warnings, 0 unconnected items. Snapshot: 17-models-top.png. No commit made.
