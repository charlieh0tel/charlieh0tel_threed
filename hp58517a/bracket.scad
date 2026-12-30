// Symmetricom 58517A-05Q Mounting Plate
// 68 mm overall width + Stepped-down Top & Bottom end flanges with wrapped step fillet
// Center pedestal matched to 144 mm chassis body length
// Interior 58x136mm pattern: Counterbored (bottom) for M3 pan-head screws (ISO 7045)
// End flange holes: Countersunk (top) for #6 / #8 bugle-head drywall screws
// Units: mm

// --- Chassis Pattern & M3 Pan-Head Counterbore Parameters ---
pattern_x = 58.0;       // Chassis hole spacing (width)
pattern_y = 136.0;      // Chassis hole spacing (length)
chassis_hole_d = 3.4;   // Close-fit clearance for M3 (ISO 273)
chassis_cb_d = 6.2;     // Bottom counterbore diameter (ISO 7045 M3 max head = 5.6 mm)
chassis_cb_h = 3.0;     // Bottom counterbore depth (leaves 3.0 mm solid web at 6.0 mm center_t)

// --- Plate & Stepped Flange Dimensions ---
plate_w = 68.0;         // Overall width (58 mm pattern + 5 mm margin per side)
center_l = 144.0;       // Center pedestal length (matched to chassis body; 4 mm margin past holes)
plate_total_l = 178.0;  // Overall length including top & bottom flanges (17 mm flange per end)
center_t = 6.0;         // Center pedestal thickness
flange_t = 3.2;         // Stepped-down end flange thickness
step_fillet_r = 1.5;    // Concave fillet radius wrapped around the pedestal step
corner_r = 3.0;         // Outer corner fillet radius

// --- Top & Bottom Flange Mounting Holes (#6 / #8 Drywall Screws) ---
flange_hole_x = 46.0;   // Flange hole spacing across width (2 holes per end)
flange_hole_y = 162.5;  // Flange hole spacing along length (centered past step fillet)
flange_hole_d = 4.5;    // Shank clearance for #6 (3.5 mm) and #8 (4.2 mm) drywall screws
flange_csk_d = 9.0;     // Top countersink outer diameter (clears ~8.2–8.5 mm bugle heads)
flange_csk_h = 2.6;     // Top countersink depth

$fn = 64;

module rounded_rect(w, l, r) {
    hull() {
        for (x = [-w/2 + r, w/2 - r])
            for (y = [-l/2 + r, l/2 - r])
                translate([x, y]) circle(r = r);
    }
}

module pedestal_with_fillet(w, l, r, h_ped, r_fil) {
    union() {
        // Main pedestal body
        linear_extrude(height = h_ped)
            rounded_rect(w, l, r);

        // Concave fillet swept continuously around the pedestal perimeter (including corners)
        minkowski() {
            linear_extrude(height = 0.01)
                rounded_rect(w, l, r);
            rotate_extrude()
                difference() {
                    square([r_fil, r_fil]);
                    translate([r_fil, r_fil]) circle(r = r_fil);
                }
        }
    }
}

module counterbore_bottom(d_hole, d_cb, h_cb, total_h) {
    translate([0, 0, -0.1])
        cylinder(h = total_h + 0.2, d = d_hole);
    translate([0, 0, -0.05])
        cylinder(h = h_cb + 0.05, d = d_cb);
}

module countersink_top(d_hole, d_csk, h_csk, surface_z) {
    translate([0, 0, -0.1])
        cylinder(h = surface_z + 0.2, d = d_hole);
    translate([0, 0, surface_z - h_csk])
        cylinder(h = h_csk + 0.05, d1 = d_hole, d2 = d_csk);
}

difference() {
    union() {
        // Full-length base layer at flange thickness (3.2 mm)
        linear_extrude(height = flange_t)
            rounded_rect(plate_w, plate_total_l, corner_r);

        // Raised center pedestal + wrapped fillet, trimmed cleanly to the 68 mm side walls
        intersection() {
            linear_extrude(height = center_t)
                rounded_rect(plate_w, plate_total_l, corner_r);

            union() {
                linear_extrude(height = center_t)
                    rounded_rect(plate_w, center_l, corner_r);

                translate([0, 0, flange_t])
                    pedestal_with_fillet(plate_w, center_l, corner_r, center_t - flange_t, step_fillet_r);
            }
        }
    }

    // 4x Chassis holes (58 x 136 mm, counterbored from bottom for M3 pan heads)
    for (x = [-pattern_x/2, pattern_x/2]) {
        for (y = [-pattern_y/2, pattern_y/2]) {
            translate([x, y, 0])
                counterbore_bottom(chassis_hole_d, chassis_cb_d, chassis_cb_h, center_t);
        }
    }

    // 4x Top & Bottom Flange mounting holes (2 per end, countersunk into the 3.2 mm flange)
    for (x = [-flange_hole_x/2, flange_hole_x/2]) {
        for (y = [-flange_hole_y/2, flange_hole_y/2]) {
            translate([x, y, 0])
                countersink_top(flange_hole_d, flange_csk_d, flange_csk_h, flange_t);
        }
    }
}
