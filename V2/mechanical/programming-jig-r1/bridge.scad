// Underside view, USB at bottom. TP1 left, TP5 right.
// 0.8 mm PILOT holes: drill to fit measured pogo barrels before use.
pin_hole_d = 0.8;
plate_t = 6;
output_mode = "print"; // "print" for STL, "laser" for 2D DXF/SVG
$fn = 64;
module bridge() {
    difference() {
        cube([76.2, 11.2, plate_t]);
        for (x = [5.6, 70.6])
            translate([x, 5.6, -1]) cylinder(h=plate_t+2, d=2.2);
        for (x = [30, 33, 36, 39, 42])
            translate([x, 5.7, -1]) cylinder(h=plate_t+2, d=pin_hole_d);
    }
}
assert(pin_hole_d > 0 && pin_hole_d <= 2.2, "Check barrel spacing / remaining material");
assert(plate_t > 0);
if (output_mode == "laser") projection(cut=false) bridge();
else bridge();
