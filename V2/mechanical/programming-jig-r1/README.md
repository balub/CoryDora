# CoryDora V2 programming bridge — R1

A small removable bridge over the five underside test pads, located by the two nearby M2 mounting holes. Five pogo pins face the PCB; two screws, spacers and nuts hold contact during programming. No hinge, latch, full-board nest or extra PCB. Remove the board from its enclosure first.

![Assembly concept](assembly.png)

## Make one

- **Print:** `bridge-pilot.stl`, 76.2 × 11.2 × 6 mm. Print flat, no supports. Its five **0.8 mm pilot holes need drilling to your measured pogo barrel diameter**. The two M2 clearance holes are nominal 2.2 mm; check their fit too.
- **Configure before printing:** open `bridge.scad`, change `pin_hole_d`, export STL. `plate_t` is also editable. Start with a small fit coupon or a scrap hole; do not assume a universal press-fit allowance.
- **Laser cut:** `laser-layer-cut-2.dxf` or `.svg`, **cut two identical layers from 3 mm sheet** and stack them. Millimetres, 1:1, no kerf compensation. The same pilot holes need drilling; glue the two layers together after aligning their M2 holes. Set `output_mode = "laser"` in the SCAD file and export DXF/SVG, or rerun `build.py --pin-hole DIAMETER` for configured cutting files. Very small holes may be better marked and drilled than laser cut.
- `bridge.step` is the exchange solid with the default pilot holes. All default exported files are pilot versions, not a confirmed fit for your pins.

## Hardware and height

Five existing pogo pins, two M2 screws with nuts, and two equal-height insulating spacers. Use the two mounting holes nearest the pad row (H3/H4); no new PCB holes. Insulating washers or spacer material must support only the existing mounting-hole regions. Retain pogo barrels mechanically if shouldered; otherwise use a small amount of adhesive around the stationary barrel only, clear of the plunger. Solder and insulate the tails individually. Keep short wiring and add strain relief outside the bridge.

The pin hole diameter is configurable. Pin length and travel are accommodated by barrel insertion depth and the two spacers, rather than a fixed printed stand-off.

Let **P** be the unloaded tip projection from the bridge's PCB-facing surface, **C** the chosen compression within that pin's rated working travel, and **G** the gap from that surface to the PCB underside. Set **G = P − C**. Measure projection after pin retention; choose equal spacer lengths to establish that gap. All five pins must compress without bottoming out. Check that the bridge and tails clear nearby solder joints and components. Select M2 screw length for the measured PCB + gap + bridge + washers + nut stack; do not assume a fixed screw length.

## Alignment and wiring

**View the underside with USB at the bottom.** The test pads are now along the top edge; TP1 is leftmost and TP5 rightmost. Laser contours are symmetrical: mark TP1 on the assembled bridge against the real board before wiring. Viewing from the opposite face reverses the row.

| Pin | Signal | PCB centre X/Y, mm | Bridge X/Y, mm |
| --- | --- | --- | --- |
| TP1 | SWCLK | 128 / 123.5 | 30 / 5.7 |
| TP2 | SWDIO | 131 / 123.5 | 33 / 5.7 |
| TP3 | RESET | 134 / 123.5 | 36 / 5.7 |
| TP4 | 3.3 V | 137 / 123.5 | 39 / 5.7 |
| TP5 | GND | 140 / 123.5 | 42 / 5.7 |

Bridge origin is its upper-left corner in the stated underside view. M2 hole centres: (5.6, 5.6) and (70.6, 5.6); span 65 mm. Pads are nominal 1.5 mm diameter, 3 mm pitch. The pin tip contact footprint must fit the pads; barrel diameter alone does not establish that.

## First physical fit check

1. Disconnect battery, USB and programmer. Print the cut SVG at 100% with no fit-to-page; check a ruler and the 65 mm mounting span against the actual board before making the part.
2. Fit and retain the five pins, then set equal spacers using the projection/compression method above. Try the bridge gently with no power. Confirm every tip centres on its pad and no spring reaches its travel limit; snug the screws lightly. Screws locate the bridge but are not intended to crush the board or acrylic.
3. With the programmer disconnected, verify each wire reaches its intended PCB net while mounted and check for shorts between adjacent pins. Route and insulate the wiring before applying power.
4. Follow [the existing bootloader procedure](../../firmware/bootloader/README.md) for the real programmer and board. When using its programmer-powered procedure, keep USB-C and battery disconnected, use a verified 3.3 V supply at TP4, and never apply 5 V there. Run target detection before programming.

## Verification and handoff

Current KiCad position export confirms all five pad and both mounting coordinates. The bridge is a valid single solid and its STL is watertight. `verification.json` records source-board hash and dimensions. The bottom-layer drawing was inspected for the placement concept; no exact component-volume collision test or physical fit/contact test has been performed. This is a first prototype. Remaining work: choose actual pin bore, measure tip projection/travel, set spacers, and test on the real board. No KiCad source was modified.

To rebuild all outputs using the installed FreeCAD runtime on this Mac:

```sh
cd /Users/balubabu/projects/hardware/CoryDora/V2
PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib /Applications/FreeCAD.app/Contents/Resources/bin/python mechanical/programming-jig-r1/build.py --pin-hole 1.3
```

`1.3` above is an example, not the size of your pins. A configured run produces `bridge-sized.stl` and updates STEP/laser files. The validation still reports physical fit untested. No commit made.
