// Amber filter holder for the blackout hood (slim light box): a ring glued on top of the hood top, round the camera
// window, with a pocket the amber disc drops into flush with its top. The phone then lies flat on the holder and the
// disc. Replaces gluing the disc under the window.
//
// Sizes come from cad/lightbox_slim.py (it prints them): camera window 62.97 mm, amber disc 74.97 x 2.8 mm.
// The holder's opening is the same as the window, so line the two edges up by eye when gluing (no spigot: anything
// inside the window would eat into the camera's keep-out clearance).
//
// Print flat, as exported (glue face down), in black PLA or PETG: no supports. Glue it to the acrylic with epoxy or
// cyanoacrylate (acrylic cement doesn't bond PLA/PETG), or double-sided foam tape.
//
//   openscad --export-format binstl -o ../stl/blue-transilluminator-amber-holder.stl amber-holder.scad

window_d = 62.97;      // hood-top camera window (lightbox_slim.py)
amber_d  = 74.97;      // amber disc (lightbox_slim.py)
amber_t  = 2.8;        // amber acrylic, measured
fit      = 0.4;        // pocket clearance on the diameter
recess   = amber_t + 0.1;   // pocket depth: the disc sits flush, a hair below the top
floor_t  = 1.2;        // under the disc
rim      = 7;          // ring outside the pocket
lift_notch = 8;        // finger notch in the pocket wall, to lift the disc out

$fn = 128;

H  = floor_t + recess;
OD = amber_d + fit + 2 * rim;
echo(str("holder ", OD, " mm x ", H, " mm; pocket ", amber_d + fit, " x ", recess, " mm; opening ", window_d, " mm"));

difference() {
    cylinder(d = OD, h = H);
    translate([0, 0, -1]) cylinder(d = window_d, h = H + 2);                   // the window
    translate([0, 0, floor_t]) cylinder(d = amber_d + fit, h = H);              // pocket for the disc
    translate([0, 0, H - 0.6]) cylinder(d1 = amber_d + fit, d2 = amber_d + fit + 1.2, h = 0.61);   // lead-in
    // finger notch at the pocket's edge so the disc can be lifted out
    translate([(amber_d + fit) / 2, 0, floor_t]) cylinder(d = lift_notch, h = H);
}
