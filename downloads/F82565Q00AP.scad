// Microwave door lever, rebuilt from microwave.stl (units: mm)
// Y = width direction; profiles are in the X-Z plane

// --- widths along Y ---
w_tip = 18;
w_neck = 13.5;
w_ear_left = 2;
w_crank = 12.25;
w_body_blade = 39.25;
w_body = 8.5;
w_ear_right = 3.5;

// --- pivot pins ---
pin_d = 4.98;
pin_x = 53.78;
pin_z = 31.97;
pin_len_left = 5.97;
pin_len_right = 5.27;

eps = 0.01;  // overlap so pieces fuse
$fn = 64;

y_tip = 0;
y_neck = y_tip + w_tip;
y_ear_left = y_neck + w_neck;
y_crank = y_ear_left + w_ear_left;
y_body_blade = y_crank + w_crank;
y_body = y_body_blade + w_body_blade;
y_ear_right = y_body + w_body;
y_end = y_ear_right + w_ear_right;

// --- profiles [x, z] ---
p_tip = [[17.22, 21.54], [14.71, 16.07], [0.64, 22.55], [0.03, 24.78], [0.22, 25.18], [5.18, 27.04]];
p_neck = [[20.05, 11.67], [14.01, 14.46], [13.07, 12.43], [3.09, 17.05], [7.23, 26.12], [17.24, 21.55], [16.39, 19.68], [22.46, 16.88]];
p_ear_left = [[38.23, 27.34], [40.67, 32.65], [49.80, 37.34], [53.89, 38.07], [59.09, 36.01], [60.02, 30.95], [57.42, 27.73], [57.26, 26.68], [57.58, 25.73], [58.72, 24.69], [64.53, 22.36], [62.36, 16.85]];
p_ear_left1 = [[23.33, 10.16], [14.01, 14.46], [13.07, 12.43], [3.10, 17.05], [7.24, 26.12], [17.25, 21.55], [16.39, 19.68], [25.74, 15.38]];
p_crank = [[4.80, 14.05], [27.33, 3.65], [36.52, 0.04], [57.21, 3.73], [63.46, 19.65], [39.08, 29.13], [32.39, 14.59], [9.79, 24.96]];
p_body_blade = [[86.54, 4.27], [74.98, 8.89], [75.11, 9.05], [61.56, 14.07], [63.62, 19.58], [63.48, 19.66], [39.10, 29.14], [27.38, 3.66], [36.54, 0.06], [69.89, 6.01], [84.86, 0.06]];
p_body = [[63.52, 19.67], [57.28, 3.76], [36.55, 0.07], [27.39, 3.67], [39.13, 29.15]];
p_ear_right = [[27.39, 3.68], [36.55, 0.07], [57.30, 3.76], [64.61, 22.39], [58.79, 24.72], [57.81, 25.52], [57.49, 26.09], [57.35, 27.11], [57.63, 28.08], [60.06, 30.98], [59.17, 36.04], [53.97, 38.11], [49.86, 37.38], [40.74, 32.68]];

module slab(pts, y0, w) {
    translate([0, y0 + w + eps, 0]) rotate([90, 0, 0])
        linear_extrude(w + 2*eps) polygon(pts);
}
module pin(y0, len) {
    translate([pin_x, y0, pin_z]) rotate([-90, 0, 0]) cylinder(d = pin_d, h = len);
}

union() {
    slab(p_tip, y_tip, w_tip);
    slab(p_neck, y_neck, w_neck);
    slab(p_ear_left, y_ear_left, w_ear_left);
    slab(p_ear_left1, y_ear_left, w_ear_left);
    slab(p_crank, y_crank, w_crank);
    slab(p_body_blade, y_body_blade, w_body_blade);
    slab(p_body, y_body, w_body);
    slab(p_ear_right, y_ear_right, w_ear_right);
    pin(y_crank - eps, pin_len_left);
    pin(y_end - eps, pin_len_right);
}