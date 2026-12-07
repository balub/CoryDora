# CoryDora V2 acrylic case — R1 review model

**Provisional: battery dimensions and retention are pending. Do not release these drawings for production yet.**

Created in Autodesk Fusion around the supplied `CoryDora_V2.step`. The editable Fusion archive includes the imported assembly, separate acrylic components, sketches, extrusion history and reference standoffs. The STEP is an exchange copy. `assembly.png` is a Fusion viewport export; keycaps, knob, fastener heads and battery are not included in the supplied STEP/model. The cyan layer indicates a frosted/clear accent; illumination is not guaranteed or designed here.

## Geometry

- Case: 88.2 × 93.2 mm, outside R9; five nominal 3 mm sheets, 15 mm total acrylic height.
- PCB STEP: 72.2 × 77.2 × 1.51 mm, R4, underside at Z=0.
- Opening: 73.6 × 78.6 mm, R4.7; 0.7 mm clearance per board edge.
- PCB mounting: 65 × 70 mm pattern; four 9 mm-long M2 female standoffs, OD 4 mm reference geometry.
- Separate case fasteners: 76.2 × 81.2 mm pattern, nominal Ø2.4 mm holes in each sheet.
- Base top Z=-9 mm; PCB underside Z=0; rim top Z=3 mm.
- USB mouth: 14 mm wide, open at the top, through upper three sheets; spans Z=-6 to +3 mm. Verify actual cable overmould fit.

## Sheet order, bottom to top

| Layer | Z span, mm | Material suggestion | Drawing |
|---|---|---|---|
| L01 base | -12 to -9 | Black acrylic, 3 mm | L01_Base.dxf |
| L02 lower spacer | -9 to -6 | Frosted clear acrylic, 3 mm | L02_Lower_spacer.dxf |
| L03 USB spacer | -6 to -3 | Black acrylic, 3 mm | L03_USB_spacer.dxf |
| L04 USB spacer | -3 to 0 | Black acrylic, 3 mm | L04_USB_spacer.dxf |
| L05 open face rim | 0 to 3 | Black acrylic, 3 mm | L05_Open_face_rim.dxf |

DXFs are millimetres, 1:1, closed final-face contours, no kerf compensation. L03–L05 have identical geometry. Cut one of each named layer. No bevels, countersinks or pockets are required. Preserve round edges in the toolpath; bulged polylines encode the corner arcs.

## Assembly and validation still required

1. Supply the battery envelope including its protection board, terminals and wire exit. Select position away from the antenna and protruding solder joints; model an insulating mounting pad, retention and cable route. Increase depth in 3 mm increments if needed and revise standoff length.
2. Print a 1:1 base drawing and check against the real board. Check the M2 hole locations, board thickness, underside solder protrusions, actual encoder/knob and keycaps.
3. Measure the acrylic stock. Run a kerf/hole coupon with the cutting shop; the nominal Ø2.4 mm acrylic holes must clear the M2 fasteners after cutting.
4. Use four M2 case bolts with nuts and non-countersunk washers. Nominal 20 mm bolts are a starting point for the 15 mm stack; verify washer/nut stack and exposed thread before ordering. Use M2 screws at both ends of the four PCB standoffs, with lengths selected for actual thread depth. Avoid loading the PCB with the perimeter fasteners.
5. Add insulating washers if needed at PCB mounts, and adhesive rubber feet beneath the base. Tighten lightly to avoid cracking acrylic; do not force a press fit.
6. Check insertion of the real USB cable, battery cable routing, key travel and enclosure stability before a full acrylic cut. No switch-retaining plate is provided; the existing soldered-switch mounting is retained.

## Verification scope

`verification.json` records zero exact solid intersections between the five acrylic bodies and all 373 bodies of the supplied STEP. This does not validate parts missing from that STEP, battery fit, screw-head fit, component STEP accuracy or changes in the live PCB since that export. No physical prototype was tested.

The sketches are editable but not fully dimension-constrained. The `sheet` parameter controls extrusion thickness; layer offsets and outlines are explicit sketch/plane geometry. Changing sheet thickness alone does not automatically rebuild the layer spacing. Use the construction script or edit the offsets consistently, then rerun fit checks and export.
