// =============================================================================
// MESIN PON / MANUAL DIE CUT PRESS MACHINE (500 x 400 mm)
// =============================================================================
// Desain 3D parametrik OpenSCAD (kompatibel OpenSCAD 2021.01+)
// Satuan: milimeter (mm)
//
// Spesifikasi Utama (sesuai permintaan):
// - Plat Alas Bawah (Base Plate)     : 500 mm (lebar muka X) x 400 mm (Y) x 20 mm (Z)
// - Plat Penekan Tengah (Press Plate): 400 mm (lebar muka X) x 300 mm (Y) x 18 mm (Z)
// - Plat Penahan Atas (Top Beam)     : 500 mm (lebar penuh X) x 100 mm (Y) x 28 mm (Z)
// - Mekanisme: Cam eksentrik ganda + tuas manual + 2 pegas balik + 4 tiang M20
// =============================================================================

/* [1. Dimensi Utama Plat] */
// Lebar muka plat alas bawah (X)
base_w = 500;           // [300:10:800]
// Kedalaman plat alas bawah (Y)
base_d = 400;           // [250:10:700]
// Tebal plat alas bawah (Z)
base_t = 20;            // [12:1:35]
// Radius sudut plat alas
base_r = 12;

// Lebar muka plat penekan tengah (X)
press_w = 400;          // [200:10:600]
// Kedalaman plat penekan tengah (Y) - proporsional (margin 50 mm keliling)
press_d = 300;          // [180:10:500]
// Tebal plat penekan tengah (Z)
press_t = 18;           // [12:1:30]
// Radius sudut plat penekan
press_r = 10;

// Lebar plat penahan atas (X) - menumpu 4 tiang luar
top_w = 500;            // [300:10:800]
// Kedalaman / sisi pendek plat penahan atas (Y) - menahan lentur
top_d = 100;            // [80:5:200]
// Tebal plat penahan atas (Z) - dibuat tebal agar tidak melengkung
top_t = 28;             // [18:2:45]
// Radius sudut plat atas
top_r = 6;

/* [2. Geometri Rangka, Tiang & Kaki] */
// Tinggi total kaki karet + rumah baja
foot_h = 32;
// Diameter luar tapak karet kaki
foot_od = 54;
// Jarak antar pusat lubang kaki dari sumbu tengah
foot_x = 215;
foot_y = 165;

// Diameter nominal 4 tiang ulir (M20)
col_d = 20;
// Posisi X dan Y pasangan tiang (dalam margin 50 mm, bebas benturan)
col_x = 226;
col_y = 28;
// Tinggi permukaan bawah plat atas dari Z=0
z_top_beam_bot = 175;
// Panjang total batang ulir tiang di atas tapak bawah
col_top_z = 296;

// Celah kerja bersih (bawah plat penekan ke atas alas) saat posisi terbuka
work_gap_open = 45;

/* [3. Mekanisme Cam, Pegas Balik & Tuas] */
// Jarak X pusat 2 poros guide & bearing cam
cam_x = 85;
// Jarak X pusat 2 rod-end bearing (heim joint)
rod_end_x = 135;

// Diameter luar outer race bearing cam besar (6209-2RS: OD 85 mm)
cam_od = 85;
// Diameter dalam (bore) bearing cam besar (6209-2RS: ID 45 mm)
cam_id = 45;
// Lebar bearing cam (6209-2RS: B 19 mm)
cam_w = 19;
// Eksentrisitas cam (phi_open 120 deg -> langkah tekan 14.25 mm)
cam_ecc = 9.5;

// Diameter poros pivot utama (POS20: bore 20 mm)
pivot_shaft_d = 20;

// Diameter poros guide chrome
guide_shaft_d = 25;
// Diameter luar pegas balik
spring_od = 40;
// Diameter kawat pegas
spring_wire_d = 4.5;
// Tinggi pegas saat posisi terbuka
spring_open_h = 68;

// Sudut tuas saat posisi terbuka (derajat dari -Y horizontal ke atas)
handle_angle_open = 85;
// Sudut tuas saat posisi menekan penuh / BDC (derajat)
handle_angle_closed = -35;
// Panjang total lengan tuas dari pusat pivot
handle_len = 440;
// Diameter batang tuas chrome
handle_d = 24;
// Panjang grip karet bergaris
grip_len = 140;
// Diameter luar grip karet
grip_od = 34;

/* [4. Kontrol Posisi & Opsi Tampilan] */
// Rasio langkah tekan (0.0 = terbuka penuh, 1.0 = menekan penuh / BDC)
stroke_ratio = 0.25;    // [0.0:0.05:1.0]
// Gunakan variabel animasi OpenSCAD ($t) jika diaktifkan
use_animation = false;
// Tampilkan detail alur ulir pada tiang dan rod-end (matikan untuk ekspor STL cepat)
show_threads = true;
// Tampilkan alas potong (cutting pad PP) opsional di area kerja
show_cutting_pad = false;
// Mode tampilan terurai (exploded view)
exploded = false;

// Resolusi kurva global
$fn = 48;

// =============================================================================
// KALKULASI KINEMATIKA & POSISI VERTIKAL
// =============================================================================
active_ratio = use_animation ? (0.5 - 0.5 * cos($t * 360)) : stroke_ratio;
exp_z = exploded ? 38 : 0;

// Sudut putar cam dari Bottom Dead Center (BDC)
phi_open = handle_angle_open - handle_angle_closed;   // 105 deg
phi = phi_open * (1 - active_ratio);
handle_angle = handle_angle_closed + phi;

// Tinggi absolut lapisan dasar (stasioner)
z_base_bot = foot_h;                                  // 32
z_base_top = z_base_bot + base_t;                     // 52
z_top_beam_top = z_top_beam_bot + top_t;              // 203

// Posisi platen & pegas saat terbuka (stroke_ratio = 0)
z_press_open_bot = z_base_top + work_gap_open;        // 97
z_press_open_top = z_press_open_bot + press_t;        // 115

saddle_h = 10;
z_spring_top_open = z_top_beam_top + spring_open_h;   // 271
z_saddle_top_open = z_spring_top_open + saddle_h;     // 281

// Kinematika cam eksentrik:
// Saat phi = 0 (BDC), pusat bearing cam berada tepat di bawah pivot: Z_cam = Z_pivot - cam_ecc
// Saat phi > 0 (terbuka), bearing berputar menuju -Y dan naik: Z_cam = Z_pivot - cam_ecc * cos(phi)
cam_r_outer = cam_od / 2;                             // 44
z_cam_open = z_saddle_top_open + cam_r_outer;         // 325
z_pivot = z_cam_open + cam_ecc * cos(phi_open);       // ~322.024

// Posisi aktual pusat bearing cam untuk active_ratio saat ini
y_cam = -cam_ecc * sin(phi);
z_cam = z_pivot - cam_ecc * cos(phi);

// Penurunan vertikal (drop) dari posisi terbuka penuh
stroke_total = cam_ecc * (1 - cos(phi_open));         // ~14.48 mm
drop = z_cam_open - z_cam;

// Tinggi aktual elemen bergerak
z_press_bot = z_press_open_bot - drop;
z_press_top = z_press_open_top - drop;
spring_curr_h = spring_open_h - drop;
z_saddle_top = z_saddle_top_open - drop;

// Dimensi komponen standar
flange_od = 56;
flange_t = 9;
barrel_od = 38;
bearing_housing_h = 38;

nut_m20_f = 30;     // Across flats M20
nut_m20_h = 16;
washer_m20_od = 36;
washer_m20_t = 3.5;

// Palet Material
col_red_paint   = [0.76, 0.07, 0.14];
col_dark_steel  = [0.16, 0.17, 0.19];
col_black_rubber= [0.10, 0.10, 0.11];
col_chrome      = [0.80, 0.83, 0.87];
col_steel       = [0.58, 0.61, 0.65];
col_zinc        = [0.72, 0.74, 0.78];
col_pad_green   = [0.14, 0.45, 0.32, 0.88];

// =============================================================================
// MODUL UTILITAS DASAR
// =============================================================================
module rounded_rect_2d(w, d, r) {
    hull() {
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * (w/2 - r), sy * (d/2 - r)])
                circle(r = r);
        }
    }
}

module rounded_plate(w, d, t, r, bevel = 1.0) {
    // Plat dengan sudut bulat dan chamfer tipis pada tepi atas & bawah
    if (bevel > 0 && t > 2 * bevel) {
        union() {
            linear_extrude(height = bevel)
                offset(r = -bevel)
                    rounded_rect_2d(w, d, r);
            translate([0, 0, bevel])
                linear_extrude(height = t - 2 * bevel)
                    rounded_rect_2d(w, d, r);
            translate([0, 0, t - bevel])
                linear_extrude(height = bevel)
                    offset(r = -bevel)
                        rounded_rect_2d(w, d, r);
        }
    } else {
        linear_extrude(height = t)
            rounded_rect_2d(w, d, r);
    }
}

module hex_nut(across_flats = 30, h = 16, bore_d = 20) {
    r_circ = across_flats / (2 * cos(30));
    color(col_zinc)
    difference() {
        union() {
            cylinder(r = r_circ, h = h, $fn = 6);
            // Chamfer visual tipis pada sisi atas/bawah mur
            translate([0, 0, 0.5])
                cylinder(r1 = across_flats/2, r2 = r_circ, h = 1.5);
            translate([0, 0, h - 2.0])
                cylinder(r1 = r_circ, r2 = across_flats/2, h = 1.5);
        }
        translate([0, 0, -0.5])
            cylinder(d = bore_d, h = h + 1);
    }
}

module washer(od = 36, id = 21, t = 3.5) {
    color(col_zinc)
    difference() {
        cylinder(d = od, h = t);
        translate([0, 0, -0.5])
            cylinder(d = id, h = t + 1);
    }
}

module socket_bolt_head(head_d = 16, head_h = 8) {
    color(col_dark_steel)
    difference() {
        cylinder(d = head_d, h = head_h);
        translate([0, 0, head_h * 0.35])
            cylinder(d = head_d * 0.52, h = head_h, $fn = 6);
    }
}

module threaded_rod(d = 20, h = 250, pitch = 2.5) {
    color(col_dark_steel)
    if (show_threads) {
        n_rings = floor(h / pitch);
        union() {
            cylinder(d = d - 1.6, h = h, $fn = 24);
            for (i = [0 : n_rings - 1]) {
                translate([0, 0, i * pitch])
                    cylinder(d1 = d - 1.4, d2 = d, h = pitch * 0.5, $fn = 24);
                translate([0, 0, i * pitch + pitch * 0.5])
                    cylinder(d1 = d, d2 = d - 1.4, h = pitch * 0.5, $fn = 24);
            }
        }
    } else {
        cylinder(d = d, h = h, $fn = 24);
    }
}

// =============================================================================
// SUB-ASSEMBLIES KOMPONEN
// =============================================================================

module leveling_foot() {
    // Kaki anti-getar karet + rumah baja (Z = 0 .. foot_h)
    rubber_h = 10;
    collar_h = foot_h - rubber_h;
    // Tapak karet bawah
    color(col_black_rubber)
    union() {
        cylinder(d1 = foot_od, d2 = foot_od - 2, h = rubber_h - 1);
        translate([0, 0, rubber_h - 1])
            cylinder(d = foot_od - 2, h = 1.5);
    }
    // Rumah baja atas
    color(col_chrome)
    translate([0, 0, rubber_h])
    difference() {
        union() {
            cylinder(d = 48, h = collar_h - 3);
            translate([0, 0, collar_h - 3])
                cylinder(d1 = 48, d2 = 44, h = 3);
        }
        // Lubang ulir tengah untuk baut pengikat dari atas
        translate([0, 0, 4])
            cylinder(d = 10.5, h = collar_h);
    }
}

module base_plate_assembly() {
    // 4 Kaki penyangga
    for (sx = [-1, 1], sy = [-1, 1]) {
        translate([sx * foot_x, sy * foot_y, 0])
            leveling_foot();
    }

    // Plat alas bawah merah 500 x 400 x 20 mm
    translate([0, 0, z_base_bot]) {
        color(col_red_paint)
        difference() {
            rounded_plate(base_w, base_d, base_t, base_r, bevel = 1.2);

            // 4 Lubang baut kaki (counterbore dari atas)
            for (sx = [-1, 1], sy = [-1, 1]) {
                translate([sx * foot_x, sy * foot_y, -0.5])
                    cylinder(d = 11, h = base_t + 1);
                translate([sx * foot_x, sy * foot_y, base_t - 8])
                    cylinder(d = 19, h = 9);
            }

            // 4 Lubang tiang ulir M20
            for (sx = [-1, 1], sy = [-1, 1]) {
                translate([sx * col_x, sy * col_y, -0.5])
                    cylinder(d = col_d + 1, h = base_t + 1);
            }

            // 4 Lubang baut jangkar meja tambahan (di area depan/belakang)
            for (sx = [-1, 1], sy = [-1, 1]) {
                translate([sx * 165, sy * 165, -0.5])
                    cylinder(d = 9, h = base_t + 1);
            }
        }

        // Baut socket M10 pengikat kaki
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * foot_x, sy * foot_y, base_t - 8])
                socket_bolt_head(16, 7.5);
        }
    }

    // Cutting pad opsional
    if (show_cutting_pad) {
        translate([0, 0, z_base_top + 0.2])
        color(col_pad_green)
            rounded_plate(press_w - 10, press_d - 10, 10, 6, bevel = 0.5);
    }
}

module threaded_column_assembly() {
    // 4 Tiang ulir vertikal M20 dengan mur, washer, & tutup karet atas
    col_start_z = z_base_bot - washer_m20_t - nut_m20_h - 4;
    col_len = col_top_z - col_start_z;

    for (sx = [-1, 1], sy = [-1, 1]) {
        translate([sx * col_x, sy * col_y, 0]) {
            // Batang ulir M20
            translate([0, 0, col_start_z])
                threaded_rod(col_d, col_len, pitch = 2.5);

            // Mur & washer bawah alas
            translate([0, 0, z_base_bot - washer_m20_t])
                washer(washer_m20_od, col_d + 1, washer_m20_t);
            translate([0, 0, z_base_bot - washer_m20_t - nut_m20_h])
                hex_nut(nut_m20_f, nut_m20_h, col_d + 0.5);

            // Washer & mur atas alas (pengunci alas)
            translate([0, 0, z_base_top])
                washer(washer_m20_od, col_d + 1, washer_m20_t);
            translate([0, 0, z_base_top + washer_m20_t])
                hex_nut(nut_m20_f, nut_m20_h, col_d + 0.5);

            // Mur & washer bawah plat penahan atas (penyetel tinggi)
            translate([0, 0, z_top_beam_bot + exp_z * 1.0 - washer_m20_t])
                washer(washer_m20_od, col_d + 1, washer_m20_t);
            translate([0, 0, z_top_beam_bot + exp_z * 1.0 - washer_m20_t - nut_m20_h])
                hex_nut(nut_m20_f, nut_m20_h, col_d + 0.5);

            // Washer & mur pengunci di atas plat penahan atas
            translate([0, 0, z_top_beam_top + exp_z * 1.0])
                washer(washer_m20_od, col_d + 1, washer_m20_t);
            translate([0, 0, z_top_beam_top + exp_z * 1.0 + washer_m20_t])
                hex_nut(nut_m20_f, nut_m20_h, col_d + 0.5);

            // Tutup karet pelindung ujung atas tiang
            translate([0, 0, col_top_z - 18])
            color(col_black_rubber)
            union() {
                cylinder(d = col_d + 4, h = 24);
                translate([0, 0, 24])
                    sphere(d = col_d + 4);
            }
        }
    }
}

module flanged_linear_bearing_housing() {
    // Rumah linear bearing berflensa hitam di atas plat penekan tengah
    color(col_dark_steel)
    union() {
        // Flange bawah
        difference() {
            cylinder(d = flange_od, h = flange_t);
            translate([0, 0, -0.5])
                cylinder(d = guide_shaft_d + 1, h = flange_t + 1);
        }
        // Barrel silinder utama
        translate([0, 0, flange_t])
        difference() {
            cylinder(d = barrel_od, h = bearing_housing_h - flange_t);
            translate([0, 0, -0.5])
                cylinder(d = guide_shaft_d + 1, h = bearing_housing_h);
        }
        // Cincin bibir atas
        translate([0, 0, bearing_housing_h - 4])
        difference() {
            cylinder(d = barrel_od + 4, h = 4);
            translate([0, 0, -0.5])
                cylinder(d = guide_shaft_d + 1, h = 5);
        }
    }
    // 4 Baut M6 pengikat flange ke plat penekan
    for (a = [45 : 90 : 315]) {
        rotate([0, 0, a])
        translate([22.5, 0, flange_t])
            socket_bolt_head(9, 5);
    }
}

module press_plate_assembly() {
    // Plat penekan tengah 400 x 300 x 18 mm + 2 rumah bearing + 2 poros guide chrome
    translate([0, 0, z_press_bot + exp_z * 0.5]) {
        color(col_red_paint)
        difference() {
            rounded_plate(press_w, press_d, press_t, press_r, bevel = 1.0);
            // Lubang dudukan poros guide (counterbore ringan)
            for (sx = [-1, 1]) {
                translate([sx * cam_x, 0, 4])
                    cylinder(d = guide_shaft_d + 0.5, h = press_t);
            }
        }

        // 2 Rumah Linear Bearing + Poros Guide Chrome
        for (sx = [-1, 1]) {
            translate([sx * cam_x, 0, press_t]) {
                flanged_linear_bearing_housing();
            }
            // Poros guide chrome dari dalam plat penekan sampai puncak saddle
            shaft_len = (z_saddle_top - z_press_bot) - 4;
            translate([sx * cam_x, 0, 4])
            color(col_chrome)
                cylinder(d = guide_shaft_d, h = shaft_len);
        }
    }
}

module top_beam_assembly() {
    // Plat penahan atas 500 x 100 x 28 mm
    translate([0, 0, z_top_beam_bot + exp_z * 1.0]) {
        color(col_red_paint)
        difference() {
            rounded_plate(top_w, top_d, top_t, top_r, bevel = 1.2);

            // 4 Lubang tiang ulir M20
            for (sx = [-1, 1], sy = [-1, 1]) {
                translate([sx * col_x, sy * col_y, -0.5])
                    cylinder(d = col_d + 1.2, h = top_t + 1);
            }

            // 2 Lubang bushing poros guide (X = ±85)
            for (sx = [-1, 1]) {
                translate([sx * cam_x, 0, -0.5])
                    cylinder(d = guide_shaft_d + 8, h = top_t + 1);
            }

            // 2 Lubang batang ulir rod-end bearing (X = ±135)
            for (sx = [-1, 1]) {
                translate([sx * rod_end_x, 0, -0.5])
                    cylinder(d = col_d + 1, h = top_t + 1);
            }
        }

        // 2 Bushing flange perunggu/baja gelap di lubang poros guide
        for (sx = [-1, 1]) {
            translate([sx * cam_x, 0, -2])
            color(col_dark_steel)
            difference() {
                union() {
                    cylinder(d = guide_shaft_d + 14, h = 4);
                    cylinder(d = guide_shaft_d + 7.8, h = top_t + 4);
                }
                translate([0, 0, -0.5])
                    cylinder(d = guide_shaft_d + 0.6, h = top_t + 5);
            }
        }
    }
}

module coil_spring(od = 40, wire_d = 4.5, h = 68, turns = 7.5) {
    // Pegas heliks manifold-safe sebagai satu polyhedron tunggal (super cepat di CGAL/STL)
    r_mean = (od - wire_d) / 2;
    r_wire = wire_d / 2;
    segs = round(turns * 24);
    ring_n = 12;
    z_start = r_wire;
    z_span = h - wire_d;
    total_ang = turns * 360;
    dz_dtheta = z_span / (total_ang * PI / 180);

    // Titik-titik penampang sepanjang heliks
    ring_pts = [
        for (i = [0 : segs])
            let(
                t = i / segs,
                ang = t * total_ang,
                cx = r_mean * cos(ang),
                cy = r_mean * sin(ang),
                cz = z_start + t * z_span,
                // Vektor tangen & frame lokal
                tx = -r_mean * sin(ang),
                ty = r_mean * cos(ang),
                tz = dz_dtheta,
                tlen = sqrt(tx*tx + ty*ty + tz*tz),
                Tx = tx/tlen, Ty = ty/tlen, Tz = tz/tlen,
                Nx = cos(ang), Ny = sin(ang), Nz = 0,
                Bx = Ty*Nz - Tz*Ny,
                By = Tz*Nx - Tx*Nz,
                Bz = Tx*Ny - Ty*Nx
            )
            for (j = [0 : ring_n - 1])
                let(a = j * 360 / ring_n)
                [
                    cx + r_wire * (cos(a) * Nx + sin(a) * Bx),
                    cy + r_wire * (cos(a) * Ny + sin(a) * By),
                    cz + r_wire * (cos(a) * Nz + sin(a) * Bz)
                ]
    ];

    // Tutup ujung awal & akhir
    p_start = [r_mean, 0, z_start];
    p_end   = [r_mean * cos(total_ang), r_mean * sin(total_ang), z_start + z_span];
    idx_start = (segs + 1) * ring_n;
    idx_end   = idx_start + 1;
    all_pts = concat(ring_pts, [p_start, p_end]);

    // Wajah-wajah segmen tabung heliks (winding order konsisten keluar)
    side_faces = [
        for (i = [0 : segs - 1])
            for (j = [0 : ring_n - 1])
                let(
                    jn = (j + 1) % ring_n,
                    a = i * ring_n + j,
                    b = i * ring_n + jn,
                    c = (i + 1) * ring_n + jn,
                    d = (i + 1) * ring_n + j
                )
                each [[a, c, b], [a, d, c]]
    ];
    cap_start = [
        for (j = [0 : ring_n - 1])
            let(jn = (j + 1) % ring_n)
            [idx_start, j, jn]
    ];
    cap_end = [
        for (j = [0 : ring_n - 1])
            let(jn = (j + 1) % ring_n, base = segs * ring_n)
            [idx_end, base + jn, base + j]
    ];

    color(col_zinc)
    union() {
        // Cincin duduk bawah & atas rata (flat ground ends)
        difference() {
            cylinder(d = od, h = wire_d * 0.75);
            translate([0, 0, -0.5])
                cylinder(d = od - 2 * wire_d, h = wire_d);
        }
        translate([0, 0, h - wire_d * 0.75])
        difference() {
            cylinder(d = od, h = wire_d * 0.75);
            translate([0, 0, -0.5])
                cylinder(d = od - 2 * wire_d, h = wire_d);
        }

        // Lilitan heliks tunggal
        polyhedron(points = all_pts, faces = concat(side_faces, cap_start, cap_end), convexity = 10);
    }
}

module cam_pusher_saddle(w = 48, d = 56, h = 10) {
    // Blok cam-follower / penekan atas pegas (menerima gaya tekan dari outer race cam)
    // Di-offset sedikit ke -Y (-5 mm) agar bidang kontaknya mencakup seluruh jejak Y_cam (-11.1 .. 0 mm)
    translate([0, -5, 0]) {
        color(col_chrome)
        difference() {
            rounded_plate(w, d, h, 5, bevel = 0.8);
            // Lubang sekrup pengunci tengah ke ujung poros guide
            translate([0, 5, 2])
                cylinder(d = 12, h = h);
        }
        // Kepala baut M10 pengunci saddle ke poros guide
        translate([0, 5, h - 2])
            socket_bolt_head(15, 5);
    }
}

module return_springs_and_saddles() {
    for (sx = [-1, 1]) {
        // Pegas tekan berada di antara top permukaan plat atas & bawah saddle
        translate([sx * cam_x, 0, z_top_beam_top + exp_z * 1.15])
            coil_spring(spring_od, spring_wire_d, spring_curr_h, turns = 7.5);

        // Saddle / blok penekan pegas
        translate([sx * cam_x, 0, z_saddle_top - saddle_h + exp_z * 1.35])
            cam_pusher_saddle(48, 56, saddle_h);
    }
}

module rod_end_bearing(pivot_h_from_beam_top, bore_d = 20) {
    // Rod-End Bearing POS20 (batang ulir M20x1.5, mur atas/bawah, mata bearing bore 20 mm)
    eye_od = 50;
    eye_w = 22;
    shank_d = 20;
    shank_bot = -top_t - washer_m20_t - nut_m20_h - 6;
    shank_top = pivot_h_from_beam_top - eye_od / 2 + 6;

    // Batang ulir M20
    translate([0, 0, shank_bot])
        threaded_rod(shank_d, shank_top - shank_bot, pitch = 2.5);

    // Mur & washer pengunci di bawah dan di atas plat atas
    translate([0, 0, -top_t - washer_m20_t])
        washer(36, shank_d + 1, washer_m20_t);
    translate([0, 0, -top_t - washer_m20_t - nut_m20_h])
        hex_nut(30, 14, shank_d + 0.5);

    translate([0, 0, 0])
        washer(36, shank_d + 1, washer_m20_t);
    translate([0, 0, washer_m20_t])
        hex_nut(30, 14, shank_d + 0.5);

    // Mur penyetel di leher mata bearing
    translate([0, 0, shank_top - 16])
        hex_nut(30, 13, shank_d + 0.5);

    // Rumah mata Heim Joint (berorientasi pada bidang Y-Z, poros arah X)
    translate([0, 0, pivot_h_from_beam_top]) {
        color(col_chrome)
        difference() {
            union() {
                rotate([0, 90, 0])
                    cylinder(d = eye_od, h = eye_w, center = true);
                // Leher transisi ke batang ulir
                hull() {
                    rotate([0, 90, 0])
                        cylinder(d = eye_od * 0.72, h = eye_w * 0.85, center = true);
                    translate([0, 0, -eye_od/2 - 6])
                        cylinder(d = shank_d + 6, h = 8);
                }
            }
            // Lubang dalam mata bearing
            rotate([0, 90, 0])
                cylinder(d = bore_d + 8, h = eye_w + 2, center = true);
        }

        // Bola dalam (spherical inner race)
        color(col_steel)
        difference() {
            intersection() {
                sphere(d = bore_d + 12);
                rotate([0, 90, 0])
                    cylinder(d = bore_d + 14, h = eye_w + 4, center = true);
            }
            rotate([0, 90, 0])
                cylinder(d = bore_d, h = eye_w + 6, center = true);
        }
    }
}

module cam_bearing(od = 85, id = 45, width = 19) {
    // Ball bearing 6209-2RS untuk eksentrik cam (outer race + bola + inner race)
    r_ball_pitch = (od + id) / 4;
    ball_d = (od - id) * 0.34;
    race_h = width;

    // Outer race
    color(col_chrome)
    difference() {
        rotate([0, 90, 0])
            cylinder(d = od, h = race_h, center = true);
        rotate([0, 90, 0])
            cylinder(d = od - (od - id) * 0.36, h = race_h + 1, center = true);
    }

    // Inner race
    color(col_steel)
    difference() {
        rotate([0, 90, 0])
            cylinder(d = id + (od - id) * 0.36, h = race_h, center = true);
        rotate([0, 90, 0])
            cylinder(d = id, h = race_h + 1, center = true);
    }

    // Bola-bola baja di antara raceway (terlihat pada tampak samping/celah seal)
    color(col_dark_steel)
    rotate([0, 90, 0])
    for (a = [0 : 30 : 330]) {
        rotate([0, 0, a])
        translate([r_ball_pitch, 0, 0])
            sphere(d = ball_d, $fn = 16);
    }
}

module cam_and_handle_assembly() {
    // Pusat pivot konsentris berada di (0, 0, z_pivot + exp_z * 1.7)
    z_piv_curr = z_pivot + exp_z * 1.7;

    // 2 Rod-End Bearing POS20 di X = ±135
    for (sx = [-1, 1]) {
        translate([sx * rod_end_x, 0, z_top_beam_top + exp_z * 1.4])
            rod_end_bearing(z_piv_curr - (z_top_beam_top + exp_z * 1.4), pivot_shaft_d);
    }

    // Poros Pivot Konsentris Utama (terbentang melewati kedua Rod-End Bearing)
    translate([0, 0, z_piv_curr]) {
        color(col_chrome)
        rotate([0, 90, 0])
            cylinder(d = pivot_shaft_d, h = rod_end_x * 2 + 46, center = true);

        // Cincin pengunci (retaining collars) di sisi luar rod-end bearing
        for (sx = [-1, 1]) {
            translate([sx * (rod_end_x + 16), 0, 0])
            color(col_dark_steel)
            rotate([0, 90, 0])
                cylinder(d = 34, h = 8, center = true);
        }

        // Rakitan berputar kaku pada poros eksentrik (berputar sebesar -phi dari posisi BDC)
        rotate([-phi, 0, 0]) {
            // Drum penghubung tengah di antara kedua cam bearing
            color(col_chrome)
            rotate([0, 90, 0])
                cylinder(d = 46, h = cam_x * 2 - cam_w + 4, center = true);

            // Spacer antara cam bearing dan rod-end bearing (konsentris)
            for (sx = [-1, 1]) {
                translate([sx * ((cam_x + rod_end_x) / 2), 0, 0])
                color(col_steel)
                rotate([0, 90, 0])
                    cylinder(d = 30, h = (rod_end_x - cam_x) - cam_w - 2, center = true);
            }

            // 2 Eksentrik Hub + Bearing Cam 6209-2RS (pusat outer bearing di [±cam_x, 0, -cam_ecc] saat BDC)
            for (sx = [-1, 1]) {
                translate([sx * cam_x, 0, -cam_ecc]) {
                    // Hub eksentrik yang menjembatani poros pivot dengan inner race ID 45 mm
                    color(col_steel)
                    rotate([0, 90, 0])
                        cylinder(d = cam_id, h = cam_w + 4, center = true);

                    // Bearing Cam Standar 6209-2RS (85 x 45 x 19 mm)
                    cam_bearing(cam_od, cam_id, cam_w);
                }
            }

            // Tuas Penekan Chrome + Grip Karet Bergaris
            // Di posisi BDC (phi = 0), handle_angle = handle_angle_closed (-30 deg dari -Y).
            // Di dalam frame rotate([-phi, 0, 0]), tuas dipasang pada sudut handle_angle_closed:
            // Gunakan rotate([-handle_angle_closed, 0, 0]) lalu mengarah ke -Y.
            rotate([-handle_angle_closed, 0, 0]) {
                // Bos pangkal tuas menempel ke drum tengah
                color(col_chrome)
                rotate([90, 0, 0])
                    cylinder(d = 34, h = 36);

                // Batang tuas utama chrome
                shaft_len_h = handle_len - grip_len;
                color(col_chrome)
                rotate([90, 0, 0])
                    cylinder(d = handle_d, h = shaft_len_h + 15);

                // Grip karet hitam bergaris di ujung tuas
                translate([0, -shaft_len_h, 0]) {
                    color(col_black_rubber)
                    rotate([90, 0, 0]) {
                        difference() {
                            union() {
                                cylinder(d1 = grip_od - 2, d2 = grip_od, h = 12);
                                translate([0, 0, 12])
                                    cylinder(d = grip_od, h = grip_len - 22);
                                translate([0, 0, grip_len - 10])
                                    sphere(d = grip_od);
                            }
                            // Alur cincin ergonomis pada grip karet
                            for (g = [20 : 12 : grip_len - 24]) {
                                translate([0, 0, g])
                                difference() {
                                    cylinder(d = grip_od + 2, h = 4);
                                    cylinder(d = grip_od - 3.5, h = 4);
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

// =============================================================================
// PERAKITAN UTAMA
// =============================================================================
module mesin_pon_assembly() {
    base_plate_assembly();
    threaded_column_assembly();
    press_plate_assembly();
    top_beam_assembly();
    return_springs_and_saddles();
    cam_and_handle_assembly();
}

mesin_pon_assembly();

// =============================================================================
// LOG DIAGNOSTIK & ESTIMASI BOBOT BAJA
// =============================================================================
steel_density = 0.00000785; // kg / mm^3
mass_base  = base_w * base_d * base_t * steel_density;
mass_press = press_w * press_d * press_t * steel_density;
mass_top   = top_w * top_d * top_t * steel_density;
mass_total_est = mass_base + mass_press + mass_top + 14.5; // + komponen poros, cam, tiang, bearing

echo("============================================================");
echo("MESIN PON / MANUAL DIE CUT PRESS (500 x 400 mm)");
echo(str("Plat Alas Bawah    : ", base_w, " x ", base_d, " x ", base_t, " mm (", round(mass_base*10)/10, " kg)"));
echo(str("Plat Penekan Tengah: ", press_w, " x ", press_d, " x ", press_t, " mm (", round(mass_press*10)/10, " kg)"));
echo(str("Plat Penahan Atas  : ", top_w, " x ", top_d, " x ", top_t, " mm (", round(mass_top*10)/10, " kg)"));
echo(str("Rasio Langkah Aktif: ", round(active_ratio * 100), "% | Drop = ", round(drop*100)/100, " mm / ", round(stroke_total*100)/100, " mm"));
echo(str("Sudut Tuas         : ", round(handle_angle*10)/10, " deg dari horizontal depan (-Y)"));
echo(str("Celah Kerja        : ", round((z_press_bot - z_base_top)*10)/10, " mm (terbuka: ", work_gap_open, " mm)"));
echo(str("Clearance Tiang-Platen (X): ", (col_x - washer_m20_od/2) - (press_w/2), " mm"));
echo(str("Clearance Tiang-Alas (X)  : ", (base_w/2) - (col_x + washer_m20_od/2), " mm"));
echo(str("Clearance Tiang-Top (Y)   : ", (top_d/2) - (col_y + washer_m20_od/2), " mm"));
echo(str("Estimasi Bobot Total      : ~", round(mass_total_est*10)/10, " kg"));
echo("============================================================");
